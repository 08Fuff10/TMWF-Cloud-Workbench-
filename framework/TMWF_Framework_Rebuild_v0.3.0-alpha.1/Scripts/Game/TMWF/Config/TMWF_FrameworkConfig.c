[BaseContainerProps(configRoot: true), BaseContainerVersion(version: 3)]
class TMWF_FrameworkConfig
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Enable verbose TMWF debug logging.", category: "Diagnostics")]
	bool m_bDebugLogging = false;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable gameplay framework services.", category: "Features")]
	bool m_bEnableGameplayServices = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable faction abstraction.", category: "Features")]
	bool m_bEnableFactions = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable squad and role services.", category: "Features")]
	bool m_bEnableSquadsAndRoles = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable loadout service.", category: "Features")]
	bool m_bEnableLoadouts = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable spawn and respawn service.", category: "Features")]
	bool m_bEnableSpawn = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable objective and territory services.", category: "Features")]
	bool m_bEnableObjectives = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable supply and economy service.", category: "Features")]
	bool m_bEnableEconomy = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable construction service.", category: "Features")]
	bool m_bEnableConstruction = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable vehicle service.", category: "Features")]
	bool m_bEnableVehicles = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable AI and director services.", category: "Features")]
	bool m_bEnableAI = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable medical abstraction.", category: "Features")]
	bool m_bEnableMedical = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable score and rank service.", category: "Features")]
	bool m_bEnableProgression = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable persistence abstraction.", category: "Features")]
	bool m_bEnablePersistence = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable admin and permission service.", category: "Features")]
	bool m_bEnableAdmin = true;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable anti-grief service.", category: "Features")]
	bool m_bEnableAntiGrief = true;


	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Enable prompt-authored TMWF scenarios.", category: "Prompt Scenarios")]
	bool m_bEnablePromptScenarios = true;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Automatically load the configured prompt scenario plan during framework initialization.", category: "Prompt Scenarios")]
	bool m_bAutoLoadPromptScenario = false;

	[Attribute(defvalue: "$profile:TMWF/Scenarios/current.tmwfplan", desc: "Path to the prompt scenario plan used by automatic loading.", category: "Prompt Scenarios")]
	string m_sPromptScenarioPlanPath = "$profile:TMWF/Scenarios/current.tmwfplan";

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Fail framework startup if automatic scenario plan loading fails.", category: "Prompt Scenarios")]
	bool m_bStrictScenarioPlan = false;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Allow server-authoritative runtime spawning for verified ENTITY directives. Keep disabled until engine acceptance passes.", category: "Prompt Scenarios")]
	bool m_bSpawnResolvedPromptEntities = false;

	[Attribute(defvalue: "12", desc: "Maximum accepted RPC requests per player per second.", params: "1 120 1", category: "Networking")]
	int m_iRpcRateLimitPerSecond = 12;

	[Attribute(defvalue: "24", desc: "Maximum short RPC burst per player.", params: "1 240 1", category: "Networking")]
	int m_iRpcBurstLimit = 24;

	[Attribute(defvalue: "60", desc: "Default faction ticket pool used when a scenario does not override it.", params: "0 10000 1", category: "Spawn")]
	int m_iDefaultFactionTickets = 60;

	[Attribute(defvalue: "10", desc: "Default respawn delay in seconds.", params: "0 600 1", category: "Spawn")]
	int m_iDefaultRespawnDelaySeconds = 10;

	[Attribute(defvalue: "1000", desc: "Default starting supplies for registered economy accounts.", params: "0 1000000 1", category: "Economy")]
	int m_iDefaultStartingSupplies = 1000;

	[Attribute(defvalue: "64", desc: "Soft AI budget for framework-managed AI groups.", params: "0 1000 1", category: "AI")]
	int m_iAIBudget = 64;

	[Attribute(defvalue: "20", desc: "Anti-grief warning threshold.", params: "1 1000 1", category: "AntiGrief")]
	int m_iAntiGriefWarningThreshold = 20;

	[Attribute(defvalue: "50", desc: "Anti-grief restriction threshold.", params: "1 1000 1", category: "AntiGrief")]
	int m_iAntiGriefRestrictionThreshold = 50;

	[Attribute(defvalue: "100", desc: "Anti-grief kick recommendation threshold.", params: "1 1000 1", category: "AntiGrief")]
	int m_iAntiGriefKickThreshold = 100;

	[Attribute(defvalue: "200", desc: "Recommended maximum tracked framework vehicles.", params: "1 2000 1", category: "Performance")]
	int m_iVehicleSoftLimit = 200;

	[Attribute(defvalue: "400", desc: "Recommended maximum tracked construction objects.", params: "1 5000 1", category: "Performance")]
	int m_iConstructionSoftLimit = 400;

	bool Validate(out string reason)
	{
		if (m_bAutoLoadPromptScenario && m_sPromptScenarioPlanPath.IsEmpty())
		{
			reason = "Prompt scenario plan path cannot be empty when automatic loading is enabled";
			return false;
		}

		if (m_iRpcRateLimitPerSecond < 1 || m_iRpcRateLimitPerSecond > 120)
		{
			reason = "RPC rate limit must be between 1 and 120";
			return false;
		}

		if (m_iRpcBurstLimit < m_iRpcRateLimitPerSecond || m_iRpcBurstLimit > 240)
		{
			reason = "RPC burst limit must be between the per-second limit and 240";
			return false;
		}

		if (m_iDefaultFactionTickets < 0 || m_iDefaultRespawnDelaySeconds < 0)
		{
			reason = "Spawn defaults cannot be negative";
			return false;
		}

		if (m_iDefaultStartingSupplies < 0 || m_iAIBudget < 0)
		{
			reason = "Economy and AI defaults cannot be negative";
			return false;
		}

		if (m_iAntiGriefWarningThreshold >= m_iAntiGriefRestrictionThreshold || m_iAntiGriefRestrictionThreshold >= m_iAntiGriefKickThreshold)
		{
			reason = "Anti-grief thresholds must increase from warning to restriction to kick";
			return false;
		}

		if (m_iVehicleSoftLimit < 1 || m_iConstructionSoftLimit < 1)
		{
			reason = "Performance soft limits must be positive";
			return false;
		}

		reason = string.Empty;
		return true;
	}
}
