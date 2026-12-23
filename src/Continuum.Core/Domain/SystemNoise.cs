using System;
using System.Collections.Generic;
using System.IO;

namespace Continuum.Core.Domain;

/// <summary>
/// Шум операционной системы, который не является рабочим контекстом
/// пользователя: фоновые системные процессы (dllhost, svchost и т.п.)
/// и системные/исполняемые файлы (каталог Windows, .dll, .exe, .sys).
/// Такие наблюдения отбрасываются до записи в сессию и не попадают
/// в план восстановления: Windows обслуживает эти процессы и файлы сама.
/// </summary>
public static class SystemNoise
{
    // Каталог Windows (%SystemRoot%); пустая строка - система без Windows.
    private static readonly string WindowsRoot = GetWindowsRoot();

    // Фоновые процессы Windows - на случай, когда путь exe недоступен
    // (защищённый процесс или QueryFullProcessImageName вернул отказ).
    private static readonly HashSet<string> BackgroundProcessNames = new(StringComparer.OrdinalIgnoreCase)
    {
        "dllhost", "svchost", "conhost", "runtimebroker", "searchhost",
        "shellexperiencehost", "startmenuexperiencehost", "textinputhost",
        "applicationframehost", "backgroundtaskhost", "searchprotocolhost",
        "searchfilterhost", "searchindexer", "wmiprvse", "tiworker",
        "trustedinstaller", "ctfmon", "sihost", "fontdrvhost", "dwm",
        "audiodg", "taskhostw", "taskhost", "spoolsv", "lsass", "csrss",
        "wininit", "winlogon", "services", "smss", "systemsettings", "lockapp",
        "system", "registry", "secure system", "memory compression",
    };

    // Пользовательские программы, которые поставляются в каталог Windows,
    // но являются обычными приложениями (например, Блокнот и Проводник).
    private static readonly HashSet<string> UserFacingWindowsPrograms = new(StringComparer.OrdinalIgnoreCase)
    {
        "notepad", "explorer", "mspaint", "calc", "cmd", "powershell", "wordpad",
        "write", "snippingtool", "taskmgr", "regedit", "charmap", "magnify",
        "osk", "control",
    };

    // Расширения библиотек и исполняемых файлов - системный шум.
    private static readonly HashSet<string> BinaryExtensions = new(StringComparer.OrdinalIgnoreCase)
    {
        ".dll", ".exe", ".sys", ".mui", ".cpl", ".ocx", ".drv", ".msi", ".msp",
        ".cab", ".winmd", ".pdb",
    };

    /// <summary>Является ли приложение фоновым или системным компонентом Windows.</summary>
    public static bool IsSystemApplication(string? applicationName, string? exePath)
    {
        var exeStem = ExeStem(exePath) ?? ExeStem(applicationName);

        if (IsUnderWindowsDirectory(exePath) && !UserFacingWindowsPrograms.Contains(exeStem ?? string.Empty))
        {
            return true;
        }

        return exeStem is not null && BackgroundProcessNames.Contains(exeStem);
    }

    /// <summary>Является ли путь системным или исполняемым файлом, а не рабочим файлом проекта.</summary>
    public static bool IsSystemFile(string? path)
    {
        if (string.IsNullOrWhiteSpace(path))
        {
            return false;
        }

        if (IsUnderWindowsDirectory(path))
        {
            return true;
        }

        var extension = Path.GetExtension(path);
        return !string.IsNullOrEmpty(extension) && BinaryExtensions.Contains(extension);
    }

    private static string? ExeStem(string? nameOrPath)
    {
        if (string.IsNullOrWhiteSpace(nameOrPath))
        {
            return null;
        }

        var fileName = Path.GetFileName(nameOrPath.Trim());
        return string.IsNullOrEmpty(fileName) ? null : Path.GetFileNameWithoutExtension(fileName);
    }

    private static bool IsUnderWindowsDirectory(string? path)
    {
        if (string.IsNullOrWhiteSpace(path) || string.IsNullOrEmpty(WindowsRoot))
        {
            return false;
        }

        string fullPath;
        try
        {
            fullPath = Path.GetFullPath(path);
        }
        catch (Exception ex) when (ex is ArgumentException or NotSupportedException or PathTooLongException)
        {
            return false;
        }

        return string.Equals(fullPath, WindowsRoot, StringComparison.OrdinalIgnoreCase)
               || fullPath.StartsWith(WindowsRoot + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase);
    }

    private static string GetWindowsRoot()
    {
        var root = Environment.GetFolderPath(Environment.SpecialFolder.Windows);
        if (string.IsNullOrWhiteSpace(root))
        {
            root = Environment.GetEnvironmentVariable("SystemRoot") ?? string.Empty;
        }

        if (string.IsNullOrWhiteSpace(root))
        {
            return string.Empty;
        }

        try
        {
            return Path.GetFullPath(root).TrimEnd(Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar);
        }
        catch
        {
            return string.Empty;
        }
    }
}
