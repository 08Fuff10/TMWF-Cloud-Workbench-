class TMWF_SquadService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_Squad> m_Squads = new map<string, ref TMWF_Squad>();
	protected ref map<int, string> m_PlayerSquads = new map<int, string>();
	protected int m_iNextSquadId = 1;
	protected bool m_bEnabled;

	override string GetId() { return "Squads"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig(); m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableSquadsAndRoles; return true; }
	override void Shutdown() { m_Squads.Clear(); m_PlayerSquads.Clear(); m_Context = null; }

	TMWF_Squad CreateSquad(string factionId, int leaderPlayerId)
	{
		if (!m_bEnabled || leaderPlayerId <= 0) return null;
		TMWF_FactionService factions = m_Context.GetFactionService();
		if (factions && factions.GetPlayerFactionId(leaderPlayerId) != factionId) return null;
		LeaveSquad(leaderPlayerId);
		string id = "SQ-" + m_iNextSquadId.ToString(); m_iNextSquadId++;
		TMWF_Squad squad = new TMWF_Squad(id, factionId, leaderPlayerId);
		m_Squads.Insert(id, squad); m_PlayerSquads.Set(leaderPlayerId, id);
		TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishSquadChanged(leaderPlayerId, string.Empty, id);
		return squad;
	}

	bool JoinSquad(int playerId, string squadId)
	{
		TMWF_Squad squad = m_Squads.Get(squadId); if (!m_bEnabled || !squad || playerId <= 0) return false;
		TMWF_FactionService factions = m_Context.GetFactionService();
		if (factions && factions.GetPlayerFactionId(playerId) != squad.GetFactionId()) return false;
		string previous = m_PlayerSquads.Get(playerId); if (previous == squadId) return true;
		LeaveSquad(playerId); if (!squad.Add(playerId)) return false;
		m_PlayerSquads.Set(playerId, squadId); TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishSquadChanged(playerId, previous, squadId); return true;
	}

	bool LeaveSquad(int playerId)
	{
		string previous = m_PlayerSquads.Get(playerId); if (previous.IsEmpty()) return true;
		TMWF_Squad squad = m_Squads.Get(previous); if (squad) squad.Remove(playerId);
		m_PlayerSquads.Remove(playerId); TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishSquadChanged(playerId, previous, string.Empty);
		if (squad && squad.Count() == 0) m_Squads.Remove(previous); return true;
	}

	TMWF_Squad GetSquad(string squadId) { return m_Squads.Get(squadId); }
	string GetPlayerSquadId(int playerId) { return m_PlayerSquads.Get(playerId); }

	bool CanAssignRole(int playerId, string roleId, int maxPerSquad)
	{
		if (maxPerSquad <= 0) return true;
		string squadId = m_PlayerSquads.Get(playerId); if (squadId.IsEmpty()) return true;
		TMWF_Squad squad = m_Squads.Get(squadId); if (!squad) return true;
		TMWF_RoleService roles = m_Context.GetRoleService(); if (!roles) return true;
		int count = 0; foreach (int memberId : squad.GetMembers()) if (memberId != playerId && roles.GetPlayerRoleId(memberId) == roleId) count++;
		return count < maxPerSquad;
	}
}
