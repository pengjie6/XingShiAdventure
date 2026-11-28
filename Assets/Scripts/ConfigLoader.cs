using System;
using System.Collections.Generic;
using UnityEngine;

public class ConfigLoader : MonoBehaviour
{
	// 主题更名「乐捏攻克难关」：master.bytes 是 BinaryFormatter 内嵌 TSV，二进制长度前缀
	// 无法安全改写，因此在反序列化成字符串后做纯文本重映射，零风险。
	private static readonly Dictionary<string, string> ConfigNameMap = new Dictionary<string, string>
	{
		{ "提奥巴德", "乐捏" },
		{ "魔法蘑菇", "捏捏菇" }, { "毒蘑菇", "紫瘟菇" }, { "木头", "木墩怪" }, { "橡果", "铁甲果" },
		{ "草莓", "爆浆莓" }, { "骷髅", "白骨卫" }, { "蜘蛛", "八足煞" }, { "幽灵", "灯笼鬼" },
		{ "眼球", "天眼怪" }, { "鱼人", "浪里鲛" }, { "水蛭", "吮血虫" }, { "火蜥蜴", "焰尾蜥" },
		{ "青蛙", "鼓嘴蛙" }, { "蛇", "青鳞蛇" }, { "龙", "烈焰蛟" },
		{ "剑", "青云剑" }, { "铁锤", "磐石锤" }, { "弓", "追风弓" }, { "铁拳套", "捏捏拳套" },
		{ "斧", "开山斧" }, { "长矛", "破云矛" }, { "短柄斧", "疾风斧" }, { "钉头锤", "震天杵" },
		{ "苦无", "影月镖" },
		{ "金币", "捏捏币" }, { "红宝石", "赤玉珠" }, { "生命", "续命丹" }, { "钥匙", "玄铁钥" }, { "炸弹", "震天炮" }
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