class TMWF_AdminService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_AdminRoleDefinition> m_Roles = new map<string, ref TMWF_AdminRoleDefinition>();
	protected ref map<string, string> m_RoleByIdentity = new map<string, string>();
	protected bool m_bEnabled;

	override string GetId() { return "Admin"; }
	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context;
		TMWF_FrameworkConfig cfg = context.GetConfig();
		m_bEnabled = cfg && cfg.m_bEnableAdmin;
		RegisterDefaults();
		return true;
	}
	override void Shutdown() { m_Roles.Clear(); m_RoleByIdentity.Clear(); m_Context = null; }

	bool AssignRole(string identityId, string roleId)
	{
		if (!m_bEnabled || identityId.IsEmpty() || !m_Roles.Contains(roleId)) return false;
		m_RoleByIdentity.Set(identityId, roleId);
		TMWF_EventService events = m_Context.GetEvents();
		if (events) events.PublishAdminRoleChanged(identityId, roleId);
		return true;
	}

	string GetRoleForIdentity(string identityId)
	{
		string roleId = m_RoleByIdentity.Get(identityId);
		if (roleId.IsEmpty()) return "User";
		return roleId;
	}

	bool HasPermission(int playerId, string permission)
	{
		if (!m_bEnabled || playerId <= 0 || permission.IsEmpty()) return false;
		TMWF_PlayerSession session = m_Context.GetPlayerSessionService().GetByPlayerId(playerId);
		if (!session) return false;
		string roleId = GetRoleForIdentity(session.GetIdentityId());
		TMWF_AdminRoleDefinition role = m_Roles.Get(roleId);
		if (!role) return false;
		return role.HasPermission(permission);
	}

	bool IsExemptFromAntiGrief(int playerId)
	{
		return HasPermission(playerId, "antigrief.exempt") || HasPermission(playerId, "*");
	}

	protected void RegisterDefaults()
	{
		m_Roles.Insert("User", new TMWF_AdminRoleDefinition("User", 0));
		TMWF_AdminRoleDefinition moderator = new TMWF_AdminRoleDefinition("Moderator", 10);
		moderator.AddPermission("player.warn").AddPermission("player.mute").AddPermission("player.kick");
		m_Roles.Insert("Moderator", moderator);
		TMWF_AdminRoleDefinition gameMaster = new TMWF_AdminRoleDefinition("GameMaster", 20);
		gameMaster.AddPermission("player.warn").AddPermission("player.kick").AddPermission("world.gamemaster");
		m_Roles.Insert("GameMaster", gameMaster);
		TMWF_AdminRoleDefinition admin = new TMWF_AdminRoleDefinition("Admin", 50);
		admin.AddPermission("player.warn").AddPermission("player.mute").AddPermission("player.kick").AddPermission("player.ban").AddPermission("server.restart").AddPermission("scenario.change").AddPermission("antigrief.exempt");
		m_Roles.Insert("Admin", admin);
		TMWF_AdminRoleDefinition superAdmin = new TMWF_AdminRoleDefinition("SuperAdmin", 100);
		superAdmin.AddPermission("*");
		m_Roles.Insert("SuperAdmin", superAdmin);
	}
}
