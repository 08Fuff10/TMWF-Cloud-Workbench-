class TMWF_PersistenceService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref TMWF_PersistentState m_State = new TMWF_PersistentState();
	protected bool m_bEnabled;

	override string GetId() { return "Persistence"; }
	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context;
		TMWF_FrameworkConfig cfg = context.GetConfig();
		m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnablePersistence;
		TMWF_EventService events = context.GetEvents();
		if (events) events.GetOnPersistenceDirty().Insert(OnPersistenceDirty);
		return true;
	}
	override void Shutdown()
	{
		if (m_Context)
		{
			TMWF_EventService events = m_Context.GetEvents();
			if (events) events.GetOnPersistenceDirty().Remove(OnPersistenceDirty);
		}
		m_Context = null;
	}

	TMWF_PersistentState GetState() { return m_State; }
	bool IsEnabled() { return m_bEnabled; }
	bool IsDirty() { return m_bEnabled && m_State && m_State.IsDirty(); }
	void MarkSaved() { if (m_State) m_State.ClearDirty(); }

	TMWF_PersistentPlayerRecord BuildPlayerRecord(int playerId)
	{
		if (!m_Context) return null;
		TMWF_PlayerSession session = m_Context.GetPlayerSessionService().GetByPlayerId(playerId);
		if (!session || session.GetIdentityId().IsEmpty()) return null;
		TMWF_PersistentPlayerRecord record = new TMWF_PersistentPlayerRecord();
		record.m_sIdentityId = session.GetIdentityId();
		TMWF_ProgressionService progression = m_Context.GetProgressionService();
		if (progression)
		{
			record.m_iXP = progression.GetXP(playerId);
			record.m_iScore = progression.GetScore(playerId);
			record.m_iRankIndex = progression.GetRankIndex(playerId);
		}
		TMWF_FactionService factions = m_Context.GetFactionService();
		if (factions) record.m_sFactionId = factions.GetPlayerFactionId(playerId);
		TMWF_RoleService roles = m_Context.GetRoleService();
		if (roles) record.m_sRoleId = roles.GetPlayerRoleId(playerId);
		TMWF_LoadoutService loadouts = m_Context.GetLoadoutService();
		if (loadouts) record.m_sLoadoutId = loadouts.GetPlayerLoadoutId(playerId);
		return record;
	}

	void CapturePlayer(int playerId)
	{
		if (!m_bEnabled || !m_State) return;
		TMWF_PersistentPlayerRecord record = BuildPlayerRecord(playerId);
		if (!record) return;
		for (int i = 0; i < m_State.m_Players.Count(); i++)
		{
			if (m_State.m_Players[i].m_sIdentityId != record.m_sIdentityId) continue;
			m_State.m_Players[i] = record;
			m_State.MarkDirty("Players");
			return;
		}
		m_State.m_Players.Insert(record);
		m_State.MarkDirty("Players");
	}

	protected void OnPersistenceDirty(string domain)
	{
		if (!m_bEnabled || !m_State) return;
		m_State.MarkDirty(domain);
	}
}
