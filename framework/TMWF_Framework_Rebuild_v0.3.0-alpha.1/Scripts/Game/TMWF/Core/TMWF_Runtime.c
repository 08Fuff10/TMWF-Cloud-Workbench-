class TMWF_Runtime
{
	protected static ref TMWF_FrameworkContext s_Context;

	static void Install(notnull TMWF_FrameworkContext context) { s_Context = context; }
	static void Reset() { s_Context = null; }
	static TMWF_FrameworkContext GetContext() { return s_Context; }

	static TMWF_NetworkService GetNetworkService() { return s_Context ? s_Context.GetNetworkService() : null; }
	static TMWF_PlayerSessionService GetPlayerSessionService() { return s_Context ? s_Context.GetPlayerSessionService() : null; }
	static TMWF_FactionService GetFactionService() { return s_Context ? s_Context.GetFactionService() : null; }
	static TMWF_SquadService GetSquadService() { return s_Context ? s_Context.GetSquadService() : null; }
	static TMWF_RoleService GetRoleService() { return s_Context ? s_Context.GetRoleService() : null; }
	static TMWF_LoadoutService GetLoadoutService() { return s_Context ? s_Context.GetLoadoutService() : null; }
	static TMWF_SpawnService GetSpawnService() { return s_Context ? s_Context.GetSpawnService() : null; }
	static TMWF_ObjectiveService GetObjectiveService() { return s_Context ? s_Context.GetObjectiveService() : null; }
	static TMWF_EconomyService GetEconomyService() { return s_Context ? s_Context.GetEconomyService() : null; }
	static TMWF_AdminService GetAdminService() { return s_Context ? s_Context.GetAdminService() : null; }
}
