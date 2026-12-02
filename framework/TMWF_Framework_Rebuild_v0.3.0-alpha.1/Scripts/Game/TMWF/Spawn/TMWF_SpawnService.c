class TMWF_SpawnService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_SpawnPointDefinition> m_Points = new map<string, ref TMWF_SpawnPointDefinition>();
	protected ref map<string, int> m_FactionTickets = new map<string, int>();
	protected ref map<int, int> m_PlayerNextSpawnTick = new map<int, int>();
	protected int m_iRespawnDelaySeconds;
	protected int m_iDefaultTickets;
	protected bool m_bEnabled;

	override string GetId() { return "Spawn"; }
	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig();
		m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableSpawn;
		if (cfg) { m_iRespawnDelaySeconds = cfg.m_iDefaultRespawnDelaySeconds; m_iDefaultTickets = cfg.m_iDefaultFactionTickets; }
		return true;
	}
	override void Shutdown() { m_Points.Clear(); m_FactionTickets.Clear(); m_PlayerNextSpawnTick.Clear(); m_Context = null; }

	bool RegisterSpawnPoint(TMWF_SpawnPointDefinition point)
	{
		if (!point || point.GetId().IsEmpty() || m_Points.Contains(point.GetId())) return false;
		m_Points.Insert(point.GetId(), point); EnsureTickets(point.GetFactionId()); return true;
	}

	bool SetSpawnPointEnabled(string id, bool enabled)
	{
		TMWF_SpawnPointDefinition point = m_Points.Get(id); if (!point) return false; point.SetEnabled(enabled);
		TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishSpawnPointStateChanged(id, enabled); return true;
	}

	TMWF_SpawnPointDefinition GetSpawnPoint(string id) { return m_Points.Get(id); }

	bool CanSpawn(int playerId, string spawnPointId)
	{
		if (!m_bEnabled || playerId <= 0) return false;
		TMWF_SpawnPointDefinition point = m_Points.Get(spawnPointId); if (!point || !point.IsEnabled()) return false;
		TMWF_FactionService factions = m_Context.GetFactionService(); if (factions && factions.GetPlayerFactionId(playerId) != point.GetFactionId()) return false;
		int nextTick = m_PlayerNextSpawnTick.Get(playerId); if (nextTick > 0 && System.GetTickCount() < nextTick) return false;
		EnsureTickets(point.GetFactionId()); return m_FactionTickets.Get(point.GetFactionId()) >= point.GetTicketCost();
	}

	bool CommitSpawn(int playerId, string spawnPointId)
	{
		if (!CanSpawn(playerId, spawnPointId)) return false;
		TMWF_SpawnPointDefinition point = m_Points.Get(spawnPointId); string factionId = point.GetFactionId();
		m_FactionTickets.Set(factionId, m_FactionTickets.Get(factionId) - point.GetTicketCost());
		m_PlayerNextSpawnTick.Set(playerId, System.GetTickCount() + m_iRespawnDelaySeconds * 1000); return true;
	}

	void AddTickets(string factionId, int amount) { EnsureTickets(factionId); int value = m_FactionTickets.Get(factionId) + amount; if (value < 0) value = 0; m_FactionTickets.Set(factionId, value); }
	int GetTickets(string factionId) { EnsureTickets(factionId); return m_FactionTickets.Get(factionId); }

	bool SetEngineRespawnEnabled(bool enabled)
	{
		if (Replication.IsRunning() && !Replication.IsServer()) return false;
		SCR_BaseGameMode gameMode = SCR_BaseGameMode.Cast(GetGame().GetGameMode()); if (!gameMode) return false;
		SCR_RespawnSystemComponent respawn = gameMode.GetRespawnSystemComponent(); if (!respawn) return false;
		respawn.ServerSetEnableRespawn(enabled); return true;
	}

	protected void EnsureTickets(string factionId)
	{
		if (factionId.IsEmpty() || m_FactionTickets.Contains(factionId)) return;
		m_FactionTickets.Insert(factionId, m_iDefaultTickets);
	}
}
