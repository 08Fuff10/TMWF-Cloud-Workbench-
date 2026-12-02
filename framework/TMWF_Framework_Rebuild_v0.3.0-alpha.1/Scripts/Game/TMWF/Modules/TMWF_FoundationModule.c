class TMWF_FoundationModule : TMWF_Module
{
	override string GetId()
	{
		return "Foundation";
	}

	override bool Initialize(TMWF_FrameworkContext context)
	{
		if (!super.Initialize(context))
			return false;

		TMWF_Log.Info("FOUNDATION", "Foundation module initialized");
		return true;
	}
}
