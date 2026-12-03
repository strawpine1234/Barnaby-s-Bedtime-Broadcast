// One-click launcher: finds Godot and runs the game in this folder.
// Build: see launcher/build.ps1
using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Windows.Forms;

static class Launcher
{
    [STAThread]
    static void Main()
    {
        string game = AppDomain.CurrentDomain.BaseDirectory.TrimEnd(Path.DirectorySeparatorChar);
        string[] places = { game, Path.GetDirectoryName(game),
            Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory) };
        string godot = places.Where(Directory.Exists)
            .SelectMany(p => Directory.GetFiles(p, "Godot_v4*win64.exe")).FirstOrDefault();
        if (godot == null || !File.Exists(Path.Combine(game, "project.godot")))
        {
            MessageBox.Show(godot == null
                ? "Godot was not found. Put Godot_v4.7.2-stable_win64.exe in this folder or on the Desktop."
                : "Keep this launcher in the game's folder, next to project.godot.", "Barnaby's Bedtime Broadcast");
            return;
        }
        Process.Start(new ProcessStartInfo(godot, "--path \"" + game + "\"")
            { UseShellExecute = false, WorkingDirectory = game });
    }
}
