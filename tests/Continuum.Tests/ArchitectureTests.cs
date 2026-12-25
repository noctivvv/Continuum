using System;
using System.Linq;
using System.Reflection;
using System.Runtime.Versioning;
using Continuum.Core.Abstractions;
using Xunit;

namespace Continuum.Tests;

public class ArchitectureTests
{
    [Fact]
    public void Core_has_no_windows_references()
    {
        // Запрещённые префиксы: ядро не должно зависеть от Windows-стеков
        string[] forbiddenPrefixes =
        [
            "PresentationFramework",
            "PresentationCore",
            "WindowsBase",
            "System.Windows.Forms",
            "System.Drawing",
            "Microsoft.Win32.Registry",
            "System.Management",
        ];

        // Берём имена всех сборок, на которые ссылается сборка ядра
        var referencedNames = typeof(IClock).Assembly
            .GetReferencedAssemblies()
            .Select(name => name.Name ?? string.Empty)
            .ToArray();

        foreach (var prefix in forbiddenPrefixes)
        {
            // Ни одно имя не должно начинаться с запрещённого префикса
            Assert.DoesNotContain(referencedNames, name => name.StartsWith(prefix, StringComparison.Ordinal));
        }

        // Дублирующая проверка через Assert.False
        var hasForbidden = referencedNames.Any(name =>
            forbiddenPrefixes.Any(prefix => name.StartsWith(prefix, StringComparison.Ordinal)));
        Assert.False(hasForbidden);
    }

    [Fact]
    public void Core_does_not_reference_app_assembly()
    {
        // Направление зависимостей одно: App -> Core.
        var referencedNames = typeof(IClock).Assembly.GetReferencedAssemblies()
            .Select(name => name.Name ?? string.Empty)
            .ToArray();

        Assert.DoesNotContain(referencedNames, name => name is "Continuum" or "Continuum.App");
    }

    [Fact]
    public void Core_targets_platform_neutral_net8()
    {
        // Без -windows: ядро собирается как обычная сборка .NET 8.
        var framework = typeof(IClock).Assembly
            .GetCustomAttribute<TargetFrameworkAttribute>()?.FrameworkName;

        Assert.Equal(".NETCoreApp,Version=v8.0", framework);
    }
}
