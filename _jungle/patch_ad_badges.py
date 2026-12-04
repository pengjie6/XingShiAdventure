# -*- coding: utf-8 -*-
"""给广告入口挂统一角标（精确插入，逐处校验锚点唯一）"""
import io, sys

PATCHES = []


def add(path, old, new, note):
    PATCHES.append((path, old, new, note))


# 1) UIShopPanelBox：新增「广告价格位」方法（白字、加大、不换行）
add(
    "Assets/Scripts/UIShopPanelBox.cs",
    "\tpublic void UpdateProduct(string price",
    "\t/// <summary>广告按钮的价格位：改成高对比白字，避免红字压暗红卡面看不清</summary>\r\n"
    "\tpublic void SetAdPriceLabel(string text)\r\n"
    "\t{\r\n"
    "\t\t_priceText.text = text;\r\n"
    "\t\t_priceText.color = Color.white;\r\n"
    "\t\t_priceText.fontSize = 34f;\r\n"
    "\t\t_priceText.enableWordWrapping = false;\r\n"
    "\t}\r\n"
    "\r\n"
    "\tpublic void UpdateProduct(string price",
    "UIShopPanelBox 新增 SetAdPriceLabel",
)

# 2) UIShopPanel：视频红宝石卡的文案与角标
add(
    "Assets/Scripts/UIShopPanel.cs",
    '                    price = item.Description;\r\n                }\r\n                _productBoxes[item.Id].UpdateProduct(price, description, imagePath, color, item.Bonus);',
    '                    price = "\u770b\u5e7f\u544a";\r\n                }\r\n                _productBoxes[item.Id].UpdateProduct(price, description, imagePath, color, item.Bonus);\r\n                if (item.Id == "productRubiesVideo")\r\n                {\r\n                    // \u89c6\u9891\u5e7f\u544a\u5361\uff1a\u4ef7\u683c\u4f4d\u6362\u6210\u9ad8\u5bf9\u6bd4\u767d\u5b57\uff0c\u518d\u6302\u4e00\u4e2a\u89d2\u6807\r\n                    _productBoxes[item.Id].SetAdPriceLabel("\u770b\u5e7f\u544a");\r\n                    UIAdBadge.Attach(_productBoxes[item.Id].GetComponent<RectTransform>());\r\n                }',
    "UIShopPanel 视频卡白字+角标",
)

# 3) UIChestsPanel：宝箱面板的广告宝箱
add(
    "Assets/Scripts/UIChestsPanel.cs",
    "\t\t_chestAdsBox.Init(_chestAdsBoxData);",
    "\t\t_chestAdsBox.Init(_chestAdsBoxData);\r\n"
    "\t\t// \u5e7f\u544a\u5b9d\u7bb1\uff1a\u6302\u4e0a\u300c\u89c6\u9891\u5e7f\u544a\u300d\u89d2\u6807\r\n"
    "\t\tUIAdBadge.Attach(_chestAdsBox.GetComponent<RectTransform>());",
    "UIChestsPanel 广告宝箱角标",
)

# 4) UIWorldPage：世界页的 ChestAds
add(
    "Assets/Scripts/UIWorldPage.cs",
    "public class UIWorldPage : MonoBehaviour\r\n{\r\n",
    "public class UIWorldPage : MonoBehaviour\r\n"
    "{\r\n"
    "\tprivate void Awake()\r\n"
    "\t{\r\n"
    "\t\t// \u4e16\u754c\u9875\u7684\u300c\u60ca\u559c\u798f\u888b\u300d\u662f\u5e7f\u544a\u5b9d\u7bb1\uff08ChestType.Ads\uff09\uff0c\u8865\u4e00\u4e2a\u89c6\u9891\u5e7f\u544a\u89d2\u6807\r\n"
    "\t\tTransform chestAds = UIAdBadge.FindDeep(transform, \"ChestAds\");\r\n"
    "\t\tif (chestAds != null)\r\n"
    "\t\t{\r\n"
    "\t\t\tUIAdBadge.Attach(chestAds as RectTransform);\r\n"
    "\t\t}\r\n"
    "\t}\r\n",
    "UIWorldPage Awake 挂角标",
)

ok = True
for path, old, new, note in PATCHES:
    with io.open(path, "r", encoding="utf-8", newline="") as f:
        src = f.read()
    n = src.count(old)
    if n != 1:
        print("[跳过] %-28s 锚点出现 %d 次: %s" % (note, n, path))
        ok = False
        continue
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(src.replace(old, new, 1))
    print("[完成] %s" % note)

sys.exit(0 if ok else 1)
