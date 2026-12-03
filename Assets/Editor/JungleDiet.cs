// 丛林闯关奇遇 - 包体瘦身
// 只调整纹理导入设置（不修改任何源图，随时可回退），然后构建 WebGL。
// 用法（命令行）：
//   Unity.exe -batchmode -nographics -quit -projectPath <项目> -executeMethod JungleDiet.RunAll -logFile build_diet.log
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

public static class JungleDiet
{
    const string OutDir = "Builds/WebGL_diet";

    // 需要特殊处理的大图：路径关键字 -> 最大边长 / 是否转 Alpha8
    static readonly (string key, int size, bool alpha8)[] Special =
    {
        // 字体图集：RGB 全白，只用到 alpha，转 Alpha8 无损，32MB -> 8MB
        ("DroidSansFallback SDF Atlas", 4096, true),
        // 主背景 / 菜单背景
        ("bg_w00.png", 768, false), ("bg_w01.png", 768, false), ("bg_w02.png", 768, false),
        ("bg_w00_menu", 768, false), ("bg_w01_menu", 768, false), ("bg_w02_menu", 768, false),
        // 背景上的横条装饰
        ("overlayTop", 1024, false), ("overlayBottom", 1024, false),
        // 武器造型
        ("Shape", 512, false),
        // 其它大图
        ("target", 512, false), ("rays", 512, false),
        ("GameLogo", 512, false), ("LiberationSans SDF Atlas", 512, false),
    };

    [MenuItem("Tools/丛林减包/1 应用纹理瘦身", false)]
    public static void ApplyDiet()
    {
        var guids = AssetDatabase.FindAssets("t:Texture2D", new[] { "Assets" });
        int changed = 0, total = 0;
        var report = new List<string>();

        foreach (var g in guids)
        {
            var path = AssetDatabase.GUIDToAssetPath(g);
            if (string.IsNullOrEmpty(path)) continue;
            if (path.StartsWith("Assets/Plugins/ByteGame")) continue;   // SDK 自带，不进包
            if (path.StartsWith("Assets/OPS/")) continue;

            var imp = AssetImporter.GetAtPath(path) as TextureImporter;
            if (imp == null) continue;
            total++;

            int target = 512;        // 默认上限 512
            bool alpha8 = false;
            foreach (var s in Special)
            {
                if (path.IndexOf(s.key, StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    target = s.size;
                    alpha8 = s.alpha8;
                    break;
                }
            }
            if (imp.maxTextureSize < target) target = imp.maxTextureSize;  // 不放大

            bool dirty = false;
            if (imp.maxTextureSize != target)
            {
                imp.maxTextureSize = target;
                dirty = true;
            }

            if (alpha8)
            {
                var ps = imp.GetDefaultPlatformTextureSettings();
                if (ps.format != TextureImporterFormat.Alpha8)
                {
                    ps.format = TextureImporterFormat.Alpha8;
                    ps.textureCompression = TextureImporterCompression.Uncompressed;
                    ps.overridden = true;
                    imp.SetPlatformTextureSettings(ps);
                    dirty = true;
                }
            }

            if (dirty)
            {
                imp.SaveAndReimport();
                changed++;
                report.Add($"{target,5}  {(alpha8 ? "Alpha8" : "")}  {path}");
            }
        }

        File.WriteAllLines("diet_report.txt", report);
        Debug.Log($"[JungleDiet] 纹理总数 {total}，调整 {changed} 张；清单见 diet_report.txt");
    }

    [MenuItem("Tools/丛林减包/2 构建 WebGL", false)]
    public static void BuildWebGL()
    {
        // 关掉调试符号，省一个 10MB 的 symbols.json，也加快构建
        PlayerSettings.WebGL.debugSymbolMode = WebGLDebugSymbolMode.Off;

        var scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray();
        Debug.Log($"[JungleDiet] 场景: {string.Join(", ", scenes)}");

        Directory.CreateDirectory(OutDir);
        var opts = new BuildPlayerOptions
        {
            scenes = scenes,
            locationPathName = Path.Combine(OutDir, "webgl"),
            target = BuildTarget.WebGL,
            options = BuildOptions.None,
        };

        var rep = BuildPipeline.BuildPlayer(opts);
        var s = rep.summary;
        Debug.Log($"[JungleDiet] 构建结果 {s.result}，总大小 {s.totalSize / 1048576.0:F2} MB，耗时 {s.totalTime}");
        if (s.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
            EditorApplication.Exit(1);
    }

    [MenuItem("Tools/丛林减包/3 一键瘦身+构建", false)]
    public static void RunAll()
    {
        ApplyDiet();
        BuildWebGL();
    }
}
