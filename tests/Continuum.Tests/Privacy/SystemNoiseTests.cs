using System;
using System.IO;
using Continuum.Core.Domain;
using Xunit;

namespace Continuum.Tests.Privacy;

/// <summary>
/// Фильтр шума ОС: фоновые процессы Windows (dllhost, svchost, ...) и
/// системные/исполняемые файлы не должны попадать в сессию и план восстановления.
/// </summary>
public sealed class SystemNoiseTests
{
    private static readonly string WindowsRoot =
        Environment.GetFolderPath(Environment.SpecialFolder.Windows);

    [Theory]
    [InlineData("dllhost", "dllhost.exe")]
    [InlineData("svchost", "svchost.exe")]
    [InlineData("RuntimeBroker", "RuntimeBroker.exe")]
    [InlineData("conhost", "conhost.exe")]
    [InlineData("ApplicationFrameHost", "ApplicationFrameHost.exe")]
    [InlineData("SearchHost", "SearchHost.exe")]
    [InlineData("ShellExperienceHost", "ShellExperienceHost.exe")]
    public void Background_windows_processes_in_system32_are_noise(string name, string exe)
    {
        var path = Path.Combine(WindowsRoot, "System32", exe);

        Assert.True(SystemNoise.IsSystemApplication(name, path));
    }

    [Fact]
    public void Known_background_process_is_noise_even_when_path_is_unknown()
    {
        Assert.True(SystemNoise.IsSystemApplication("dllhost", null));
        Assert.True(SystemNoise.IsSystemApplication("SVCHOST.EXE", null));
    }

    [Theory]
    [InlineData("notepad", "notepad.exe")]
    [InlineData("explorer", "explorer.exe")]
    public void User_facing_windows_programs_are_not_noise(string name, string exe)
    {
        var path = Path.Combine(WindowsRoot, exe);

        Assert.False(SystemNoise.IsSystemApplication(name, path));
    }

    [Fact]
    public void Ordinary_application_outside_windows_is_not_noise()
    {
        Assert.False(SystemNoise.IsSystemApplication("chrome", @"C:\Program Files\Google\Chrome\Application\chrome.exe"));
        Assert.False(SystemNoise.IsSystemApplication("code", @"C:\Users\user\AppData\Local\Programs\Microsoft VS Code\Code.exe"));
    }

    [Fact]
    public void Ordinary_source_file_is_not_system_file()
    {
        Assert.False(SystemNoise.IsSystemFile(@"C:\work\project\main.cs"));
        Assert.False(SystemNoise.IsSystemFile(@"C:\work\project\README.md"));
        Assert.False(SystemNoise.IsSystemFile(null));
    }

    [Fact]
    public void File_in_windows_directory_is_system_file()
    {
        Assert.True(SystemNoise.IsSystemFile(Path.Combine(WindowsRoot, "System32", "kernel32.dll")));
        Assert.True(SystemNoise.IsSystemFile(Path.Combine(WindowsRoot, "win.ini")));
    }

    [Theory]
    [InlineData("app.dll", true)]
    [InlineData("app.exe", true)]
    [InlineData("driver.sys", true)]
    [InlineData("resources.pri", false)]
    [InlineData("notes.txt", false)]
    public void Binary_extension_is_classified_as_system_file(string fileName, bool expected)
    {
        var path = Path.Combine(Path.GetTempPath(), "continuum-noise-tests", fileName);

        Assert.Equal(expected, SystemNoise.IsSystemFile(path));
    }
}
