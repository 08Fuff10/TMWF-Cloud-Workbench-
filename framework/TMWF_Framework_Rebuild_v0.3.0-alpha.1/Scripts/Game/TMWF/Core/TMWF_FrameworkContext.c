class TMWF_FrameworkContext
{
	protected TMWF_ServiceRegistry m_ServiceRegistry;

	void TMWF_FrameworkContext(TMWF_ServiceRegistry serviceRegistry)
	{
		m_ServiceRegistry = serviceRegistry;
	}

	TMWF_ServiceRegistry GetServices()
	{
		return m_ServiceRegistry;
	}

	TMWF_EventService GetEvents() { return TMWF_EventService.Cast(GetService("Events")); }
	TMWF_ConfigService GetConfigService() { return TMWF_ConfigService.Cast(GetService("Config")); }
	TMWF_NetworkService GetNetworkService() { return TMWF_NetworkService.Cast(GetService("Network")); }
	TMWF_PlayerSessionService GetPlayerSessionService() { return TMWF_PlayerSessionService.Cast(GetService("PlayerSessions")); }
	TMWF_GameModeBridgeService GetGameModeBridgeService() { return TMWF_GameModeBridgeService.Cast(GetService("GameModeBridge")); }
	TMWF_FactionService GetFactionService() { return TMWF_FactionService.Cast(GetService("Factions")); }
	TMWF_RoleService GetRoleService() { return TMWF_RoleService.Cast(GetService("Roles")); }
	TMWF_SquadService GetSquadService() { return TMWF_SquadService.Cast(GetService("Squads")); }
	TMWF_LoadoutService GetLoadoutService() { return TMWF_LoadoutService.Cast(GetService("Loadouts")); }
	TMWF_SpawnService GetSpawnService() { return TMWF_SpawnService.Cast(GetService("Spawn")); }
	TMWF_ObjectiveService GetObjectiveService() { return TMWF_ObjectiveService.Cast(GetService("Objectives")); }
	TMWF_TerritoryService GetTerritoryService() { return TMWF_TerritoryService.Cast(GetService("Territory")); }
	TMWF_EconomyService GetEconomyService() { return TMWF_EconomyService.Cast(GetService("Economy")); }
	TMWF_ConstructionService GetConstructionService() { return TMWF_ConstructionService.Cast(GetService("Construction")); }
	TMWF_VehicleService GetVehicleService() { return TMWF_VehicleService.Cast(GetService("Vehicles")); }
	TMWF_AIService GetAIService() { return TMWF_AIService.Cast(GetService("AI")); }
	TMWF_DirectorService GetDirectorService() { return TMWF_DirectorService.Cast(GetService("Director")); }
	TMWF_MedicalService GetMedicalService() { return TMWF_MedicalService.Cast(GetService("Medical")); }
	TMWF_ProgressionService GetProgressionService() { return TMWF_ProgressionService.Cast(GetService("Progression")); }
	TMWF_PersistenceService GetPersistenceService() { return TMWF_PersistenceService.Cast(GetService("Persistence")); }
	TMWF_AdminService GetAdminService() { return TMWF_AdminService.Cast(GetService("Admin")); }
	TMWF_AntiGriefService GetAntiGriefService() { return TMWF_AntiGriefService.Cast(GetService("AntiGrief")); }
	TMWF_MapService GetMapService() { return TMWF_MapService.Cast(GetService("Map")); }
	TMWF_ContentPackService GetContentPackService() { return TMWF_ContentPackService.Cast(GetService("ContentPacks")); }
	TMWF_ScenarioRuntimeService GetScenarioRuntimeService() { return TMWF_ScenarioRuntimeService.Cast(GetService("ScenarioRuntime")); }
	TMWF_UIService GetUIService() { return TMWF_UIService.Cast(GetService("UI")); }
	TMWF_DiagnosticsService GetDiagnosticsService() { return TMWF_DiagnosticsService.Cast(GetService("Diagnostics")); }
	TMWF_SecurityService GetSecurityService() { return TMWF_SecurityService.Cast(GetService("Security")); }

	TMWF_FrameworkConfig GetConfig()
	{
		TMWF_ConfigService service = GetConfigService();
		if (!service)
			return null;
		return service.GetConfig();
	}

	protected TMWF_Service GetService(string id)
	{
		if (!m_ServiceRegistry)
			return null;
		return m_ServiceRegistry.Get(id);
	}
}
