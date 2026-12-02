class TMWF_FactionDefinition
{
	protected string m_Id;
	protected string m_EngineFactionKey;
	protected string m_DisplayName;
	protected bool m_bPlayable;
	protected int m_iMaxPlayers;

	void TMWF_FactionDefinition(string id, string engineFactionKey, string displayName, bool playable = true, int maxPlayers = 0)
	{
		m_Id = id; m_EngineFactionKey = engineFactionKey; m_DisplayName = displayName; m_bPlayable = playable; m_iMaxPlayers = maxPlayers;
	}

	string GetId() { return m_Id; }
	string GetEngineFactionKey() { return m_EngineFactionKey; }
	string GetDisplayName() { return m_DisplayName; }
	bool IsPlayable() { return m_bPlayable; }
	int GetMaxPlayers() { return m_iMaxPlayers; }
}
