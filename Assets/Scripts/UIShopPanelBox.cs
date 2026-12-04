using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

public class UIShopPanelBox : MonoBehaviour
{
	[SerializeField]
	private TextMeshProUGUI _priceText;

	[SerializeField]
	private TextMeshProUGUI _descriptionText;

	[SerializeField]
	private TextMeshProUGUI _descriptionColoredText;

	[SerializeField]
	private Image _productImage;

	[SerializeField]
	private GameObject _bonusBadge;

	[SerializeField]
	private TextMeshProUGUI _bonusText;

	private Dictionary<object, Color> _originalColor = new Dictionary<object, Color>();

	public UIShopPanelBox Init(ShopProductConfig product)
	{
		if (_originalColor.Count == 0)
		{
			TextMeshProUGUI[] componentsInChildren = _descriptionText.GetComponentsInChildren<TextMeshProUGUI>();
			foreach (TextMeshProUGUI textMeshProUGUI in componentsInChildren)
			{
				_originalColor[textMeshProUGUI] = textMeshProUGUI.color;
			}
			_originalColor[_productImage] = _productImage.color;
			_originalColor[_priceText] = _priceText.color;
			_originalColor[_descriptionColoredText] = _descriptionColoredText.color;
		}
		return this;
	}

	private void OnEnable()
	{
		App.Instance.Player.LootManager.Events.LootUpdatedEvent += OnLootUpdated;
	}

	private void OnDisable()
	{
		if (App.IsCreated())
		{
			App.Instance.Player.LootManager.Events.LootUpdatedEvent -= OnLootUpdated;
		}
	}

	private void OnLootUpdated(LootProfile loot, int delta, CurrencyReason reason)
	{
		string lootId = loot.LootId;
		if (!(lootId == "lootCoin"))
		{
		}
	}

	public void SetPriceFont(string fontPath, string matPath)
	{
		TMP_FontAsset fontAsset = Resources.Load(fontPath, typeof(TMP_FontAsset)) as TMP_FontAsset;
		if (fontAsset == null)
		{
			return;
		}
		_priceText.font = fontAsset;
		// 用字体自带的图集材质，外挂别的字体材质会导致图集不匹配、配色异常
		Material material = new Material(fontAsset.material);
		material.EnableKeyword("OUTLINE_ON");
		material.SetFloat("_OutlineWidth", 0.25f);
		material.SetColor("_OutlineColor", Color.black);
		material.SetColor("_FaceColor", Color.white);
		_priceText.fontMaterial = material;
	}

	/// <summary>广告按钮的价格位：高对比白字 + 黑描边，任何卡面都看得清</summary>
	public void SetAdPriceLabel(string text)
	{
	_priceText.text = text;
	_priceText.enableAutoSizing = false;
	_priceText.fontSize = 30f;
	_priceText.enableWordWrapping = false;

	// 只处理价格位本身：底部长条是深色，白字最清楚。
	// 不再整卡刷白——卡面大数字已按浅棕底调成暖深棕，刷白反而看不清
	_priceText.color = Color.white;
	_priceText.faceColor = Color.white;
	_priceText.alpha = 1f;
}

	public void UpdateProduct(string price, string description, string imagePath, Color color, string bonus)
	{
		for (int num = price.Length - 1; num >= 0; num--)
		{
			if (!_priceText.font.HasCharacter(price[num]))
			{
				price = price.Remove(num, 1);
			}
		}
		_priceText.text = price;
		TextMeshProUGUI[] componentsInChildren = _descriptionText.GetComponentsInChildren<TextMeshProUGUI>();
		foreach (TextMeshProUGUI textMeshProUGUI in componentsInChildren)
		{
			textMeshProUGUI.text = description;
		}
		_descriptionColoredText.color = color;
		_productImage.sprite = Resources.Load<Sprite>(imagePath);
		_bonusText.text = bonus;
		_bonusBadge.SetActive(!string.IsNullOrEmpty(bonus));
	}

	public void SetActive(bool isActive)
	{
		UIGameButton component = GetComponent<UIGameButton>();
		component.interactable = isActive;
		component.SetDisabledExplanation("明天再来吧！");
		if (!isActive)
		{
			Color color = new Color(0.5f, 0.5f, 0.5f, 0.5f);
			TextMeshProUGUI[] componentsInChildren = _descriptionText.GetComponentsInChildren<TextMeshProUGUI>();
			foreach (TextMeshProUGUI textMeshProUGUI in componentsInChildren)
			{
				textMeshProUGUI.color = color;
			}
			_productImage.color = color;
			_priceText.color = color;
			_descriptionColoredText.color = color;
			return;
		}
		TextMeshProUGUI[] componentsInChildren2 = _descriptionText.GetComponentsInChildren<TextMeshProUGUI>();
		foreach (TextMeshProUGUI textMeshProUGUI2 in componentsInChildren2)
		{
			if (_originalColor.ContainsKey(textMeshProUGUI2))
			{
				textMeshProUGUI2.color = _originalColor[textMeshProUGUI2];
			}
		}
		if (_originalColor.ContainsKey(_productImage))
		{
			_productImage.color = _originalColor[_productImage];
		}
		if (_originalColor.ContainsKey(_priceText))
		{
			_priceText.color = _originalColor[_priceText];
		}
		if (_originalColor.ContainsKey(_descriptionColoredText))
		{
			_descriptionColoredText.color = _originalColor[_descriptionColoredText];
		}
	}
}