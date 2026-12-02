class TMWF_VehicleService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_VehicleDefinition> m_Definitions = new map<string, ref TMWF_VehicleDefinition>();
	protected ref map<string, ref TMWF_VehicleRecord> m_Records = new map<string, ref TMWF_VehicleRecord>();
	protected ref map<string, int> m_DefinitionNextAvailableTick = new map<string, int>();
	protected int m_iNextRecordId = 1;
	protected int m_iSoftLimit = 200;
	protected bool m_bEnabled;

	override string GetId() { return "Vehicles"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig(); m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableVehicles; if (cfg) m_iSoftLimit = cfg.m_iVehicleSoftLimit; return true; }
	override void Shutdown() { m_Definitions.Clear(); m_Records.Clear(); m_DefinitionNextAvailableTick.Clear(); m_Context = null; }

	bool RegisterDefinition(TMWF_VehicleDefinition definition)
	{ if (!definition || definition.GetId().IsEmpty() || m_Definitions.Contains(definition.GetId())) return false; m_Definitions.Insert(definition.GetId(), definition); return true; }

	bool CanRequest(int playerId, string definitionId, string economyAccountId)
	{
		if (!m_bEnabled || playerId <= 0 || m_Records.Count() >= m_iSoftLimit) return false; TMWF_VehicleDefinition def = m_Definitions.Get(definitionId); if (!def) return false;
		TMWF_FactionService factions = m_Context.GetFactionService(); if (factions && !def.GetFactionId().IsEmpty() && factions.GetPlayerFactionId(playerId) != def.GetFactionId()) return false;
		TMWF_RoleService roles = m_Context.GetRoleService(); if (roles && !def.GetRequiredRoleId().IsEmpty() && roles.GetPlayerRoleId(playerId) != def.GetRequiredRoleId()) return false;
		if (System.GetTickCount() < m_DefinitionNextAvailableTick.Get(definitionId)) return false;
		TMWF_EconomyService economy = m_Context.GetEconomyService(); return !economy || economy.GetAmount(economyAccountId, TMWF_EResourceKind.SUPPLIES) >= def.GetSupplyCost();
	}

	TMWF_VehicleRecord TrackSpawned(int playerId, string definitionId, string economyAccountId, IEntity entity)
	{
		if (!CanRequest(playerId, definitionId, economyAccountId)) return null; TMWF_VehicleDefinition def = m_Definitions.Get(definitionId); TMWF_EconomyService economy = m_Context.GetEconomyService();
		if (economy && def.GetSupplyCost() > 0 && !economy.Consume(economyAccountId, TMWF_EResourceKind.SUPPLIES, def.GetSupplyCost())) return null;
		string factionId = m_Context.GetFactionService() ? m_Context.GetFactionService().GetPlayerFactionId(playerId) : string.Empty;
		string id = "VEH-" + m_iNextRecordId.ToString(); m_iNextRecordId++;
		TMWF_VehicleRecord record = new TMWF_VehicleRecord(id, definitionId, factionId, playerId, entity); m_Records.Insert(id, record);
		m_DefinitionNextAvailableTick.Set(definitionId, System.GetTickCount() + def.GetCooldownSeconds() * 1000);
		TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishVehicleTracked(id, true); return record;
	}

	bool Untrack(string id) { if (!m_Records.Contains(id)) return false; m_Records.Remove(id); TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishVehicleTracked(id, false); return true; }
	int CountTracked() { return m_Records.Count(); }
}
