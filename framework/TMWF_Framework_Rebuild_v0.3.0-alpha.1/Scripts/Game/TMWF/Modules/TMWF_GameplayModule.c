class TMWF_GameplayModule : TMWF_Module
{
	override string GetId()
	{
		return "Gameplay";
	}

	override void GetRequiredModules(out array<string> requiredModules)
	{
		requiredModules.Clear();
		requiredModules.Insert("Foundation");
	}

	override bool Initialize(TMWF_FrameworkContext context)
	{
		if (!super.Initialize(context))
			return false;

		if (!context.GetFactionService() || !context.GetRoleService() || !context.GetSquadService())
			return false;

		if (!context.GetSpawnService() || !context.GetObjectiveService())
			return false;

		TMWF_Log.Info("GAMEPLAY", "Gameplay services initialized");
		return true;
	}
}
