class TMWF_RoleDefinition
{
	protected string m_Id;
	protected string m_DisplayName;
	protected int m_iMaxPerSquad;
	protected bool m_bLeaderRole;

	void TMWF_RoleDefinition(string id, string displayName, int maxPerSquad = 0, bool leaderRole = false)
	{ m_Id = id; m_DisplayName = displayName; m_iMaxPerSquad = maxPerSquad; m_bLeaderRole = leaderRole; }
	string GetId() { return m_Id; }
	string GetDisplayName() { return m_DisplayName; }
	int GetMaxPerSquad() { return m_iMaxPerSquad; }
	bool IsLeaderRole() { return m_bLeaderRole; }
}
