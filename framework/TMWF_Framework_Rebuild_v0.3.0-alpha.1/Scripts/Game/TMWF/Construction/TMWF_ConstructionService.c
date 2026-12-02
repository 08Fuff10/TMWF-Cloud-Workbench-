class TMWF_ConstructionService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_BuildDefinition> m_Definitions = new map<string, ref TMWF_BuildDefinition>();
	protected ref map<string, ref TMWF_BuildInstance> m_Instances = new map<string, ref TMWF_BuildInstance>();
	protected int m_iNextInstanceId = 1;
	protected int m_iSoftLimit = 400;
	protected bool m_bEnabled;

	override string GetId() { return "Construction"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig(); m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableConstruction; if (cfg) m_iSoftLimit = cfg.m_iConstructionSoftLimit; return true; }
	override void Shutdown() { m_Definitions.Clear(); m_Instances.Clear(); m_Context = null; }

	bool RegisterDefinition(TMWF_BuildDefinition definition)
	{ if (!definition || definition.GetId().IsEmpty() || m_Definitions.Contains(definition.GetId())) return false; m_Definitions.Insert(definition.GetId(), definition); return true; }

	bool CanBuild(int playerId, string definitionId, string economyAccountId)
	{
		if (!m_bEnabled || playerId <= 0 || m_Instances.Count() >= m_iSoftLimit) return false;
		TMWF_BuildDefinition def = m_Definitions.Get(definitionId); if (!def) return false;
		string factionId = m_Context.GetFactionService() ? m_Context.GetFactionService().GetPlayerFactionId(playerId) : string.Empty;
		if (def.GetMaxPerFaction() > 0 && CountForFaction(definitionId, factionId) >= def.GetMaxPerFaction()) return false;
		TMWF_EconomyService economy = m_Context.GetEconomyService(); return !economy || economy.GetAmount(economyAccountId, TMWF_EResourceKind.CONSTRUCTION) >= def.GetSupplyCost();
	}

	TMWF_BuildInstance CommitBuild(int playerId, string definitionId, string economyAccountId, vector position, IEntity entity = null)
	{
		if (!CanBuild(playerId, definitionId, economyAccountId)) return null;
		TMWF_BuildDefinition def = m_Definitions.Get(definitionId); TMWF_EconomyService economy = m_Context.GetEconomyService();
		if (economy && def.GetSupplyCost() > 0 && !economy.Consume(economyAccountId, TMWF_EResourceKind.CONSTRUCTION, def.GetSupplyCost())) return null;
		string factionId = m_Context.GetFactionService() ? m_Context.GetFactionService().GetPlayerFactionId(playerId) : string.Empty;
		string id = "BUILD-" + m_iNextInstanceId.ToString(); m_iNextInstanceId++;
		TMWF_BuildInstance instance = new TMWF_BuildInstance(id, definitionId, factionId, playerId, position, entity); m_Instances.Insert(id, instance);
		TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishConstructionChanged(id, true); return instance;
	}

	bool RemoveBuild(string instanceId)
	{
		if (!m_Instances.Contains(instanceId)) return false; m_Instances.Remove(instanceId); TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishConstructionChanged(instanceId, false); return true;
	}

	int CountForFaction(string definitionId, string factionId)
	{ int count = 0; foreach (string id, TMWF_BuildInstance instance : m_Instances) if (instance.GetDefinitionId() == definitionId && instance.GetFactionId() == factionId) count++; return count; }
	int CountTracked() { return m_Instances.Count(); }
}
