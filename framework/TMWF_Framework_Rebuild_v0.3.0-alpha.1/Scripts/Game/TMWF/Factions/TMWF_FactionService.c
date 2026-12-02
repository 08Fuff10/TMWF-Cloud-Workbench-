class TMWF_FactionService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_FactionDefinition> m_Definitions = new map<string, ref TMWF_FactionDefinition>();
	protected ref map<int, string> m_PlayerFactions = new map<int, string>();
	protected ref map<string, TMWF_EFactionRelation> m_Relations = new map<string, TMWF_EFactionRelation>();
	protected bool m_bEnabled;

	override string GetId() { return "Factions"; }

	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context;
		TMWF_FrameworkConfig cfg = context.GetConfig();
		m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableFactions;
		return true;
	}

	override void Shutdown()
	{
		m_Definitions.Clear(); m_PlayerFactions.Clear(); m_Relations.Clear(); m_Context = null;
	}

	bool RegisterFaction(TMWF_FactionDefinition definition)
	{
		if (!definition || definition.GetId().IsEmpty() || m_Definitions.Contains(definition.GetId())) return false;
		m_Definitions.Insert(definition.GetId(), definition); return true;
	}

	TMWF_FactionDefinition GetFaction(string id) { return m_Definitions.Get(id); }
	string GetPlayerFactionId(int playerId) { return m_PlayerFactions.Get(playerId); }

	bool AssignPlayerFaction(int playerId, string factionId, bool applyToEngine = true)
	{
		if (!m_bEnabled || playerId <= 0) return false;
		TMWF_FactionDefinition def = m_Definitions.Get(factionId);
		if (!def || !def.IsPlayable()) return false;

		string previous = m_PlayerFactions.Get(playerId);
		if (previous == factionId) return true;
		if (def.GetMaxPlayers() > 0 && CountPlayers(factionId) >= def.GetMaxPlayers()) return false;

		if (applyToEngine && !TryApplyEngineFaction(playerId, def)) return false;
		m_PlayerFactions.Set(playerId, factionId);
		TMWF_EventService events = m_Context.GetEvents();
		if (events) events.PublishFactionChanged(playerId, previous, factionId);
		return true;
	}

	int CountPlayers(string factionId)
	{
		int count = 0;
		foreach (int playerId, string assigned : m_PlayerFactions) if (assigned == factionId) count++;
		return count;
	}

	void SetRelation(string a, string b, TMWF_EFactionRelation relation)
	{
		if (a.IsEmpty() || b.IsEmpty()) return;
		m_Relations.Set(MakeRelationKey(a, b), relation);
		m_Relations.Set(MakeRelationKey(b, a), relation);
	}

	TMWF_EFactionRelation GetRelation(string a, string b)
	{
		if (a == b && !a.IsEmpty()) return TMWF_EFactionRelation.FRIENDLY;
		string key = MakeRelationKey(a, b);
		if (!m_Relations.Contains(key)) return TMWF_EFactionRelation.NEUTRAL;
		return m_Relations.Get(key);
	}

	protected string MakeRelationKey(string a, string b) { return a + "::" + b; }

	protected bool TryApplyEngineFaction(int playerId, TMWF_FactionDefinition definition)
	{
		if (Replication.IsRunning() && !Replication.IsServer()) return false;
		if (definition.GetEngineFactionKey().IsEmpty()) return true;

		FactionManager baseManager = GetGame().GetFactionManager();
		SCR_FactionManager manager = SCR_FactionManager.Cast(baseManager);
		if (!baseManager || !manager) return false;
		Faction faction = baseManager.GetFactionByKey(definition.GetEngineFactionKey());
		if (!faction) return false;

		PlayerManager playerManager = GetGame().GetPlayerManager();
		if (!playerManager) return false;
		SCR_ChimeraCharacter character = SCR_ChimeraCharacter.Cast(playerManager.GetPlayerControlledEntity(playerId));
		if (!character) return false;
		return manager.SetPlayerFaction(character, faction);
	}
}
