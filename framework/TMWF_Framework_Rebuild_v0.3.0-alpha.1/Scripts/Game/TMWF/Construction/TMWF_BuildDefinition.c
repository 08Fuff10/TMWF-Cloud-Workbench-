class TMWF_BuildDefinition
{
	protected string m_Id;
	protected ResourceName m_Prefab;
	protected string m_Category;
	protected int m_iSupplyCost;
	protected int m_iMaxPerFaction;

	void TMWF_BuildDefinition(string id, ResourceName prefab, string category, int supplyCost, int maxPerFaction = 0)
	{ m_Id = id; m_Prefab = prefab; m_Category = category; m_iSupplyCost = supplyCost; m_iMaxPerFaction = maxPerFaction; }
	string GetId() { return m_Id; }
	ResourceName GetPrefab() { return m_Prefab; }
	string GetCategory() { return m_Category; }
	int GetSupplyCost() { return m_iSupplyCost; }
	int GetMaxPerFaction() { return m_iMaxPerFaction; }
}
