class TMWF_ConfigService : TMWF_Service
{
	protected ResourceName m_ConfigResource;
	protected ref TMWF_FrameworkConfig m_Config;
	protected TMWF_FrameworkContext m_Context;
	protected bool m_bLoadedFromResource;

	void TMWF_ConfigService(ResourceName configResource = ResourceName.Empty)
	{
		m_ConfigResource = configResource;
	}

	override string GetId()
	{
		return "Config";
	}

	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context;

		if (!Load())
			return false;

		TMWF_Log.SetDebugEnabled(m_Config.m_bDebugLogging);
		TMWF_Log.Info("CONFIG", "Configuration ready");

		TMWF_EventService events = m_Context.GetEvents();
		if (events)
			events.PublishConfigLoaded(m_ConfigResource, m_bLoadedFromResource);

		return true;
	}

	TMWF_FrameworkConfig GetConfig()
	{
		return m_Config;
	}

	ResourceName GetResource()
	{
		return m_ConfigResource;
	}

	bool IsLoadedFromResource()
	{
		return m_bLoadedFromResource;
	}

	bool Reload()
	{
		if (!Load())
			return false;

		TMWF_Log.SetDebugEnabled(m_Config.m_bDebugLogging);

		TMWF_EventService events;
		if (m_Context)
			events = m_Context.GetEvents();
		if (events)
			events.PublishConfigLoaded(m_ConfigResource, m_bLoadedFromResource);

		return true;
	}

	override void Shutdown()
	{
		m_Context = null;
		m_Config = null;
		m_bLoadedFromResource = false;
	}

	protected bool Load()
	{
		m_bLoadedFromResource = false;

		if (m_ConfigResource == ResourceName.Empty)
		{
			m_Config = new TMWF_FrameworkConfig();
			return ValidateConfig();
		}

		m_Config = SCR_ConfigHelperT<TMWF_FrameworkConfig>.GetConfigObject(m_ConfigResource);
		if (!m_Config)
		{
			TMWF_Log.Error("CONFIG", "Failed to load framework config: " + m_ConfigResource);
			return false;
		}

		m_bLoadedFromResource = true;
		return ValidateConfig();
	}

	protected bool ValidateConfig()
	{
		if (!m_Config)
		{
			TMWF_Log.Error("CONFIG", "Configuration instance is null");
			return false;
		}

		string reason;
		if (!m_Config.Validate(reason))
		{
			TMWF_Log.Error("CONFIG", "Invalid configuration: " + reason);
			return false;
		}

		return true;
	}
}
