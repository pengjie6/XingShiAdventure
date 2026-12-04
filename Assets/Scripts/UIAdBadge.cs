using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 统一的「视频广告」角标。
///
/// 背景：抖音审核要求「所有会拉起激励视频的按钮，必须有显著的视频广告标识」。
/// 原来商店里只有一行 30 号的红字「观看视频」压在暗红卡面上，宝箱卡更是只有一张小图标，
/// 审核判定「广告标识不清晰 / 缺失」。
///
/// 这里用代码生成一个高对比角标（深底 + 白字 + 白描边），不依赖任何美术资源，
/// 挂到广告按钮卡片的左上角即可。所有广告入口共用同一套外观，保证一致性。
///
/// 用法：
///     UIAdBadge.Attach(cardRectTransform);
///     UIAdBadge.Attach(cardRectTransform, "视频广告");
/// </summary>
public static class UIAdBadge
{
    public const string DefaultText = "视频广告";

    private const string BadgeName = "AdBadge";
    private const float FontSize = 26f;
    private const float PaddingX = 10f;
    private const float Height = 44f;
    private const float Inset = 6f;

    private static TMP_FontAsset _fontAsset;

    /// <summary>取中文字体（DroidSansFallback SDF 含中文，且已打进包里）</summary>
    private static TMP_FontAsset FontAsset
    {
        get
        {
            if (_fontAsset == null)
            {
                _fontAsset = Resources.Load<TMP_FontAsset>("Fonts & Materials/DroidSansFallback SDF");
            }
            if (_fontAsset == null)
            {
                _fontAsset = TMP_Settings.defaultFontAsset;
            }
            return _fontAsset;
        }
    }

    /// <summary>
    /// 在卡片左上角挂一个「视频广告」角标。
    /// 重复调用不会叠加（已存在则直接返回）。
    /// </summary>
    public static RectTransform Attach(RectTransform card, string text = DefaultText)
    {
        if (card == null)
        {
            return null;
        }

        Transform existing = card.Find(BadgeName);
        if (existing != null)
        {
            return existing as RectTransform;
        }

        // --- 根节点 ---
        GameObject root = new GameObject(BadgeName, typeof(RectTransform));
        RectTransform rect = root.GetComponent<RectTransform>();
        rect.SetParent(card, false);
        rect.anchorMin = new Vector2(0f, 1f);
        rect.anchorMax = new Vector2(0f, 1f);
        rect.pivot = new Vector2(0f, 1f);
        rect.anchoredPosition = new Vector2(Inset, -Inset);
        rect.localScale = Vector3.one;

        // --- 白色描边底（比内层大 3px，形成一圈白边）---
        GameObject border = new GameObject("Border", typeof(RectTransform));
        RectTransform borderRect = border.GetComponent<RectTransform>();
        borderRect.SetParent(rect, false);
        borderRect.anchorMin = Vector2.zero;
        borderRect.anchorMax = Vector2.one;
        borderRect.offsetMin = new Vector2(-3f, -3f);
        borderRect.offsetMax = new Vector2(3f, 3f);
        Image borderImage = border.AddComponent<Image>();
        borderImage.color = new Color(1f, 1f, 1f, 0.95f);
        borderImage.raycastTarget = false;

        // --- 深色底 ---
        GameObject background = new GameObject("Background", typeof(RectTransform));
        RectTransform bgRect = background.GetComponent<RectTransform>();
        bgRect.SetParent(rect, false);
        bgRect.anchorMin = Vector2.zero;
        bgRect.anchorMax = Vector2.one;
        bgRect.offsetMin = Vector2.zero;
        bgRect.offsetMax = Vector2.zero;
        Image bgImage = background.AddComponent<Image>();
        // 深红偏黑：既是「广告」的警示色，又能和游戏里的红色卡面区分开
        bgImage.color = new Color(0.13f, 0.03f, 0.04f, 0.92f);
        bgImage.raycastTarget = false;

        // --- 文字 ---
        GameObject textGo = new GameObject("Text", typeof(RectTransform));
        RectTransform textRect = textGo.GetComponent<RectTransform>();
        textRect.SetParent(rect, false);
        textRect.anchorMin = Vector2.zero;
        textRect.anchorMax = Vector2.one;
        textRect.offsetMin = Vector2.zero;
        textRect.offsetMax = Vector2.zero;

        TextMeshProUGUI label = textGo.AddComponent<TextMeshProUGUI>();
        label.font = FontAsset;
        label.text = text;
        label.fontSize = FontSize;
        label.color = Color.white;
        label.alignment = TextAlignmentOptions.Center;
        label.enableWordWrapping = false;
        label.overflowMode = TextOverflowModes.Overflow;
        label.raycastTarget = false;

        // 尺寸按文字长度算，保证「视频广告」四个字放得下不挤
        float width = Mathf.Max(96f, text.Length * FontSize + PaddingX * 2f);
        rect.sizeDelta = new Vector2(width, Height);

        // 放到最上层，避免被卡片的图盖住
        rect.SetAsLastSibling();
        return rect;
    }

    /// <summary>按名字递归找一个子物体（用于场景里没有序列化引用的广告按钮）</summary>
    public static Transform FindDeep(Transform root, string name)
    {
        if (root == null)
        {
            return null;
        }
        if (root.name == name)
        {
            return root;
        }
        for (int i = 0; i < root.childCount; i++)
        {
            Transform found = FindDeep(root.GetChild(i), name);
            if (found != null)
            {
                return found;
            }
        }
        return null;
    }
}
