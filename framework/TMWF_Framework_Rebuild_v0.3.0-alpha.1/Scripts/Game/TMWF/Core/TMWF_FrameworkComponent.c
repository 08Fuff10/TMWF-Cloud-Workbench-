[ComponentEditorProps(category: "TMWF/Framework", description: "Bootstraps the TMWF framework")]
class TMWF_FrameworkComponentClass : ScriptComponentClass
{
}

class TMWF_FrameworkComponent : ScriptComponent
{
	[Attribute("", UIWidgets.ResourcePickerThumbnail, "Optional TMWF framework .conf. Empty uses built-in defaults.", "conf class=TMWF_FrameworkConfig inheritedClasses=false")]
	protected ResourceName m_ConfigResource;

	protected ref TMWF_ServiceRegistry m_ServiceRegistry;
	protected ref TMWF_ModuleRegistry m_ModuleRegistry;
	protected ref TMWF_FrameworkContext m_Context;
	protected TMWF_EFrameworkState m_eState = TMWF_EFrameworkState.STOPPED;

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		StartFramework();
	}

	override void OnDelete(IEntity owner)
	{
		ShutdownFramework();
		super.OnDelete(owner);
	}

	TMWF_EFrameworkState GetState()
	{
		return m_eState;
	}

	TMWF_FrameworkContext GetContext()
	{
		return m_Context;
	}

	protected void StartFramework()
	{
		if (m_eState == TMWF_EFrameworkState.RUNNING || m_eState == TMWF_EFrameworkState.STARTING)
			return;

		m_eState = TMWF_EFrameworkState.STARTING;
		TMWF_Runtime.Reset();
		TMWF_Log.Info("CORE", "Starting TMWF " + TMWF_Version.GetVersionString());

		m_ServiceRegistry = new TMWF_ServiceRegistry();
		m_ModuleRegistry = new TMWF_ModuleRegistry();
		m_Context = new TMWF_FrameworkContext(m_ServiceRegistry);

		if (!RegisterCoreServices())
		{
			FailStartup("Core service registration failed");
			return;
		}

		if (!RegisterCoreModules())
		{
			FailStartup("Core module registration failed");
			return;
		}

		if (!m_ServiceRegistry.InitializeAll(m_Context))
		{
			FailStartup("Service initialization failed");
			return;
		}

		TMWF_Runtime.Install(m_Context);

		if (!m_ModuleRegistry.InitializeAll(m_Context))
		{
			FailStartup("Module initialization failed");
			return;
		}

		if (!m_ModuleRegistry.StartAll())
		{
			FailStartup("Module startup failed");
			return;
		}

		SetState(TMWF_EFrameworkState.RUNNING);
		TMWF_Log.Info("CORE", "Framework is running");
	}

	protected bool RegisterCoreServices()
	{
		if (!m_ServiceRegistry.Register(new TMWF_EventService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_ConfigService(m_ConfigResource))) return false;
		if (!m_ServiceRegistry.Register(new TMWF_SecurityService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_NetworkService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_PlayerSessionService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_GameModeBridgeService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_DiagnosticsService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_FactionService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_RoleService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_SquadService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_ProgressionService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_LoadoutService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_SpawnService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_ObjectiveService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_TerritoryService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_EconomyService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_ConstructionService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_VehicleService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_AIService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_DirectorService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_MedicalService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_PersistenceService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_AdminService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_AntiGriefService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_MapService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_ContentPackService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_ScenarioRuntimeService())) return false;
		if (!m_ServiceRegistry.Register(new TMWF_UIService())) return false;
		return true;
	}

	protected bool RegisterCoreModules()
	{
		if (!m_ModuleRegistry.Register(new TMWF_FoundationModule())) return false;
		return m_ModuleRegistry.Register(new TMWF_GameplayModule());
	}

	protected void FailStartup(string reason)
	{
		TMWF_Log.Error("CORE", reason);
		SetState(TMWF_EFrameworkState.FAILED);
		ShutdownRegistries();
	}

	protected void ShutdownFramework()
	{
		if (m_eState == TMWF_EFrameworkState.STOPPED)
			return;

		SetState(TMWF_EFrameworkState.STOPPING);
		ShutdownRegistries();
		m_eState = TMWF_EFrameworkState.STOPPED;
		TMWF_Log.Info("CORE", "Framework stopped");
	}

	protected void ShutdownRegistries()
	{
		if (m_ModuleRegistry)
			m_ModuleRegistry.ShutdownAll();

		TMWF_Runtime.Reset();

		if (m_ServiceRegistry)
			m_ServiceRegistry.Clear();

		m_Context = null;
		m_ModuleRegistry = null;
		m_ServiceRegistry = null;
	}

	protected void SetState(TMWF_EFrameworkState state)
	{
		if (m_eState == state)
			return;

		TMWF_EFrameworkState previousState = m_eState;
		m_eState = state;

		if (!m_Context)
			return;

		TMWF_EventService events = m_Context.GetEvents();
		if (events)
			events.PublishFrameworkStateChanged(previousState, state);
	}
}
