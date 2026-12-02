class TMWF_LoadoutDefinition
{
	protected string m_Id;
	protected string m_EngineLoadoutName;
	protected string m_FactionId;
	protected string m_RoleId;
	protected int m_iMinimumRankIndex;
	protected bool m_bEnabled;

	void TMWF_LoadoutDefinition(string id, string engineLoadoutName, string factionId = string.Empty, string roleId = string.Empty, int minimumRankIndex = 0, bool enabled = true)
	{ m_Id = id; m_EngineLoadoutName = engineLoadoutName; m_FactionId = factionId; m_RoleId = roleId; m_iMinimumRankIndex = minimumRankIndex; m_bEnabled = enabled; }
	string GetId() { return m_Id; }
	string GetEngineLoadoutName() { return m_EngineLoadoutName; }
	string GetFactionId() { return m_FactionId; }
	string GetRoleId() { return m_RoleId; }
	int GetMinimumRankIndex() { return m_iMinimumRankIndex; }
	bool IsEnabled() { return m_bEnabled; }
}
