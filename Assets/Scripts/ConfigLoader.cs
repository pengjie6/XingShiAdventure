using System;
using System.Collections.Generic;
using UnityEngine;

public class ConfigLoader : MonoBehaviour
{
	// 主题更名「御风跨越险途」：master.bytes 是 BinaryFormatter 内嵌 TSV，二进制长度前缀
	// 无法安全改写，因此在反序列化成字符串后做纯文本重映射，零风险。
	private static readonly Dictionary<string, string> ConfigNameMap = new Dictionary<string, string>
	{
		{ "魔法弗雷德", "风朔" },
		{ "提奥巴德", "云倾" },
		{ "魔法蘑菇", "岚菇" },
		{ "毒蘑菇", "瘴纹菇" },
		{ "火蜥蜴", "熔羽蜥" },
		{ "铁拳套", "流云拳套" },
		{ "短柄斧", "裂岩斧" },
		{ "钉头锤", "碎岳杵" },
		{ "红宝石", "青玉髓" },
		{ "木头", "古木卫" },
		{ "橡果", "岩栗卫" },
		{ "草莓", "赤晶莓" },
		{ "骷髅", "白骨哨" },
		{ "蜘蛛", "崖蛛" },
		{ "幽灵", "雾灯魂" },
		{ "眼球", "穹瞳" },
		{ "鱼人", "云鲛" },
		{ "水蛭", "噬风蛭" },
		{ "青蛙", "鸣涧蛙" },
		{ "宝箱", "宝匣怪" },
		{ "长矛", "穿云枪" },
		{ "铁锤", "磐岳锤" },
		{ "苦无", "影羽镖" },
		{ "金币", "云纹币" },
		{ "生命", "回风丹" },
		{ "钥匙", "云纹钥" },
		{ "炸弹", "裂石雷" },
		{ "蛇", "青鳞蚺" },
		{ "龙", "苍冥蛟" },
		{ "剑", "青岚剑" },
		{ "斧", "开岳斧" },
		{ "弓", "逐风弓" },
	};

	public static string RemapConfigNames(string text)
	{
		if (string.IsNullOrEmpty(text))
		{
			return text;
		}
		foreach (KeyValuePair<string, string> kv in ConfigNameMap)
		{
			text = text.Replace(kv.Key, kv.Value);
		}
		return text;
	}

	private static void ApplyConfigNameRemap(ConfigsData data)
	{
		if (data == null)
		{
			return;
		}
		data.HeroConfigs = RemapConfigNames(data.HeroConfigs);
		data.WeaponConfigs = RemapConfigNames(data.WeaponConfigs);
		data.MonsterConfigs = RemapConfigNames(data.MonsterConfigs);
		data.LootConfigs = RemapConfigNames(data.LootConfigs);
		data.RewardConfigs = RemapConfigNames(data.RewardConfigs);
		data.MissionConfigs = RemapConfigNames(data.MissionConfigs);
	}

	public void LoadAll(Action<ConfigsData> onConfigAllUpdated)
	{
		ConfigsData configsDataFromDisk = LoadFromDisk();
		// 全量中文化：远程配置表（Google Sheets）里的 Title/Name 是英文，会把本地中文名覆盖掉，
		// 因此固定使用本地内置配置（本地配置里已经是中文）。如需恢复联网配置，删除下一行即可。
		ApplyConfigNameRemap(configsDataFromDisk);
		onConfigAllUpdated(configsDataFromDisk);
	}

	private ConfigsData LoadFromDisk()
	{
		ConfigsData configsData = MonoSingleton<ConfigsManager>.Instance.LoadFromDiskBuiltIn();
		if (configsData == null)
		{
			UnityEngine.Debug.LogWarning("Major fail. Can't load built-in configurations!");
		}
		// 全量中文化：不再读取 persistentDataPath 下的旧缓存（旧缓存里是英文名称，
		// 且版本号可能更高，会覆盖掉内置的中文配置）。如需恢复缓存逻辑，把下面三行取消注释即可。
		// ConfigsData configsData2 = MonoSingleton<ConfigsManager>.Instance.LoadFromDiskCached();
		// if (configsData2 != null && configsData != null && configsData2.Version > configsData.Version)
		// {
		// 	return configsData2;
		// }
		return configsData;
	}

	private void CheckWebVersion(int currentVersion, Action onNoUpdatedNeeded, Action onConfigUpdateNeeded)
	{
		Action<int> onVersionDownloaded = delegate(int webVersion)
		{
			if (webVersion > currentVersion)
			{
				onConfigUpdateNeeded();
			}
			else
			{
				onNoUpdatedNeeded();
			}
		};
		Action<string> onError = delegate
		{
			onNoUpdatedNeeded();
		};
		MonoSingleton<ConfigsManager>.Instance.DownloadConfigsVersion(onVersionDownloaded, onError);
	}

	private void LoadFromWeb(Action<ConfigsData> onConfigAllUpdated, Action<string> onErrorContinue)
	{
		MonoSingleton<ConfigsManager>.Instance.DownloadConfigs(onConfigAllUpdated, onErrorContinue);
	}
}