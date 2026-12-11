using System;
using System.Collections.Generic;
using UnityEngine;

public class ConfigLoader : MonoBehaviour
{
	// 主题更名「风崖追逐云影」：master.bytes 是 BinaryFormatter 内嵌 TSV，二进制长度前缀
	// 无法安全改写，因此在反序列化成字符串后做纯文本重映射，零风险。
	private static readonly Dictionary<string, string> ConfigNameMap = new Dictionary<string, string>
	{
		{ "魔法弗雷德", "云逐" },
		{ "提奥巴德", "崖影" },
		{ "魔法蘑菇", "影菇" },
		{ "毒蘑菇", "瘴影菇" },
		{ "火蜥蜴", "焰影蜥" },
		{ "铁拳套", "逐影拳套" },
		{ "短柄斧", "断崖斧" },
		{ "钉头锤", "碎云杵" },
		{ "红宝石", "黛玉髓" },
		{ "木头", "崖木卫" },
		{ "橡果", "云栗卫" },
		{ "草莓", "赤霞莓" },
		{ "骷髅", "雾骨哨" },
		{ "蜘蛛", "云崖蛛" },
		{ "幽灵", "影灯魂" },
		{ "眼球", "云穹瞳" },
		{ "鱼人", "影鲛" },
		{ "水蛭", "噬云蛭" },
		{ "青蛙", "云涧蛙" },
		{ "宝箱", "云影匣" },
		{ "长矛", "贯云枪" },
		{ "铁锤", "沉崖锤" },
		{ "苦无", "幻影镖" },
		{ "金币", "云影币" },
		{ "生命", "回云丹" },
		{ "钥匙", "云影钥" },
		{ "炸弹", "裂崖雷" },
		{ "蛇", "黛鳞蚺" },
		{ "龙", "玄云蛟" },
		{ "剑", "黛青剑" },
		{ "斧", "开云斧" },
		{ "弓", "追影弓" },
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