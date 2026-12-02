class TMWF_RoleService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_RoleDefinition> m_Definitions = new map<string, ref TMWF_RoleDefinition>();
	protected ref map<int, string> m_PlayerRoles = new map<int, string>();
	protected bool m_bEnabled;

	override string GetId() { return "Roles"; }
	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig();
		m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableSquadsAndRoles;
		RegisterDefaults(); return true;
	}
	override void Shutdown() { m_Definitions.Clear(); m_PlayerRoles.Clear(); m_Context = null; }

	bool RegisterRole(TMWF_RoleDefinition definition)
	{
		if (!definition || definition.GetId().IsEmpty() || m_Definitions.Contains(definition.GetId())) return false;
		m_Definitions.Insert(definition.GetId(), definition); return true;
	}
	TMWF_RoleDefinition GetRole(string id) { return m_Definitions.Get(id); }
	string GetPlayerRoleId(int playerId) { return m_PlayerRoles.Get(playerId); }

	bool AssignRole(int playerId, string roleId)
	{
		if (!m_bEnabled || playerId <= 0 || !m_Definitions.Contains(roleId)) return false;
		TMWF_SquadService squads = m_Context.GetSquadService();
		TMWF_RoleDefinition role = m_Definitions.Get(roleId);
		if (squads && !squads.CanAssignRole(playerId, roleId, role.GetMaxPerSquad())) return false;
		string previous = m_PlayerRoles.Get(playerId);
		m_PlayerRoles.Set(playerId, roleId);
		TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishRoleChanged(playerId, previous, roleId);
		return true;
	}

	protected void RegisterDefaults()
	{
		RegisterRole(new TMWF_RoleDefinition("Rifleman", "Rifleman"));
		RegisterRole(new TMWF_RoleDefinition("Medic", "Medic", 2));
		RegisterRole(new TMWF_RoleDefinition("Engineer", "Engineer", 2));
		RegisterRole(new TMWF_RoleDefinition("MachineGunner", "Machine Gunner", 2));
		RegisterRole(new TMWF_RoleDefinition("AntiTank", "Anti-Tank", 2));
		RegisterRole(new TMWF_RoleDefinition("Sniper", "Sniper", 1));
		RegisterRole(new TMWF_RoleDefinition("Crewman", "Crewman"));
		RegisterRole(new TMWF_RoleDefinition("Pilot", "Pilot"));
		RegisterRole(new TMWF_RoleDefinition("Officer", "Officer", 1, true));
	}
}
