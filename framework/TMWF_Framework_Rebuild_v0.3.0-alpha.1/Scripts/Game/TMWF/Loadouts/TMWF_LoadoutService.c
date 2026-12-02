class TMWF_LoadoutService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_LoadoutDefinition> m_Definitions = new map<string, ref TMWF_LoadoutDefinition>();
	protected ref map<int, string> m_PlayerLoadouts = new map<int, string>();
	protected bool m_bEnabled;

	override string GetId() { return "Loadouts"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig(); m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableLoadouts; return true; }
	override void Shutdown() { m_Definitions.Clear(); m_PlayerLoadouts.Clear(); m_Context = null; }

	bool RegisterLoadout(TMWF_LoadoutDefinition definition)
	{
		if (!definition || definition.GetId().IsEmpty() || m_Definitions.Contains(definition.GetId())) return false;
		m_Definitions.Insert(definition.GetId(), definition); return true;
	}

	TMWF_LoadoutDefinition GetLoadout(string id) { return m_Definitions.Get(id); }
	string GetPlayerLoadoutId(int playerId) { return m_PlayerLoadouts.Get(playerId); }

	bool CanUse(int playerId, string loadoutId)
	{
		if (!m_bEnabled || playerId <= 0) return false;
		TMWF_LoadoutDefinition def = m_Definitions.Get(loadoutId); if (!def || !def.IsEnabled()) return false;
		TMWF_FactionService factions = m_Context.GetFactionService();
		if (factions && !def.GetFactionId().IsEmpty() && factions.GetPlayerFactionId(playerId) != def.GetFactionId()) return false;
		TMWF_RoleService roles = m_Context.GetRoleService();
		if (roles && !def.GetRoleId().IsEmpty() && roles.GetPlayerRoleId(playerId) != def.GetRoleId()) return false;
		TMWF_ProgressionService progression = m_Context.GetProgressionService();
		if (progression && progression.GetRankIndex(playerId) < def.GetMinimumRankIndex()) return false;
		return ResolveEngineLoadout(def) != null || def.GetEngineLoadoutName().IsEmpty();
	}

	bool SelectLoadout(int playerId, string loadoutId)
	{
		if (!CanUse(playerId, loadoutId)) return false;
		string previous = m_PlayerLoadouts.Get(playerId); m_PlayerLoadouts.Set(playerId, loadoutId);
		TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishLoadoutChanged(playerId, previous, loadoutId);
		return true;
	}

	SCR_BasePlayerLoadout ResolveEngineLoadout(TMWF_LoadoutDefinition definition)
	{
		if (!definition || definition.GetEngineLoadoutName().IsEmpty()) return null;
		SCR_LoadoutManager manager = GetGame().GetLoadoutManager(); if (!manager) return null;
		string factionKey = string.Empty;
		TMWF_FactionDefinition factionDef = m_Context.GetFactionService() ? m_Context.GetFactionService().GetFaction(definition.GetFactionId()) : null;
		if (factionDef) factionKey = factionDef.GetEngineFactionKey();
		return manager.GetLoadoutByName(definition.GetEngineLoadoutName(), factionKey);
	}
}
