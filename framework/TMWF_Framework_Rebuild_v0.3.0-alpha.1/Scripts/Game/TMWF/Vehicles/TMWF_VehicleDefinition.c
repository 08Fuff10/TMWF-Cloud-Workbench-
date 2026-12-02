class TMWF_VehicleDefinition
{
	protected string m_Id;
	protected ResourceName m_Prefab;
	protected string m_FactionId;
	protected string m_Category;
	protected int m_iSupplyCost;
	protected int m_iCooldownSeconds;
	protected string m_RequiredRoleId;

	void TMWF_VehicleDefinition(string id, ResourceName prefab, string factionId, string category, int supplyCost, int cooldownSeconds = 0, string requiredRoleId = string.Empty)
	{ m_Id = id; m_Prefab = prefab; m_FactionId = factionId; m_Category = category; m_iSupplyCost = supplyCost; m_iCooldownSeconds = cooldownSeconds; m_RequiredRoleId = requiredRoleId; }
	string GetId() { return m_Id; }
	ResourceName GetPrefab() { return m_Prefab; }
	string GetFactionId() { return m_FactionId; }
	string GetCategory() { return m_Category; }
	int GetSupplyCost() { return m_iSupplyCost; }
	int GetCooldownSeconds() { return m_iCooldownSeconds; }
	string GetRequiredRoleId() { return m_RequiredRoleId; }
}
