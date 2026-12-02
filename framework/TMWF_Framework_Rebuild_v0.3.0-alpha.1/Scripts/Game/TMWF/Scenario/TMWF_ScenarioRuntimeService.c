class TMWF_ScenarioRuntimeService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref TMWF_ScenarioPlan m_Plan;
	protected ref map<string, string> m_Rules = new map<string, string>();
	protected ref map<string, ref TMWF_ScenarioObjectiveBinding> m_ObjectiveBindings = new map<string, ref TMWF_ScenarioObjectiveBinding>();
	protected ref array<ref TMWF_ScenarioDirective> m_PendingDeployments = {};
	protected string m_sScenarioId;
	protected string m_sScenarioTitle;
	protected string m_sScenarioMapId;
	protected bool m_bEnabled;
	protected bool m_bApplied;

	override string GetId() { return "ScenarioRuntime"; }

	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context;
		TMWF_FrameworkConfig cfg = context.GetConfig();
		m_bEnabled = cfg && cfg.m_bEnablePromptScenarios;
		if (!m_bEnabled)
			return true;

		if (Replication.IsRunning() && !Replication.IsServer())
			return true;

		if (cfg.m_bAutoLoadPromptScenario && !cfg.m_sPromptScenarioPlanPath.IsEmpty())
		{
			string reason;
			if (!LoadAndApply(cfg.m_sPromptScenarioPlanPath, reason))
			{
				TMWF_Log.Error("SCENARIO", reason);
				if (cfg.m_bStrictScenarioPlan)
					return false;
			}
		}
		return true;
	}

	override void Shutdown()
	{
		m_Plan = null;
		m_Rules.Clear();
		m_ObjectiveBindings.Clear();
		m_PendingDeployments.Clear();
		m_sScenarioId = string.Empty;
		m_sScenarioTitle = string.Empty;
		m_sScenarioMapId = string.Empty;
		m_bApplied = false;
		m_Context = null;
	}

	bool LoadAndApply(string path, out string reason)
	{
		reason = string.Empty;
		if (!m_bEnabled)
		{
			reason = "Prompt scenarios are disabled";
			return false;
		}
		if (m_bApplied)
		{
			reason = "A scenario plan has already been applied in this process; restart before replacing the active plan";
			return false;
		}
		TMWF_ScenarioPlan parsed;
		if (!TMWF_ScenarioPlanParser.Load(path, parsed, reason))
			return false;
		if (!Apply(parsed, reason))
			return false;
		m_Plan = parsed;
		m_bApplied = true;
		TMWF_Log.Info("SCENARIO", "Applied prompt scenario plan: " + m_sScenarioId + " (" + parsed.Count().ToString() + " directives)");
		return true;
	}

	string GetScenarioId() { return m_sScenarioId; }
	string GetScenarioTitle() { return m_sScenarioTitle; }
	string GetScenarioMapId() { return m_sScenarioMapId; }
	bool IsApplied() { return m_bApplied; }
	string GetRule(string key) { return m_Rules.Get(key); }
	TMWF_ScenarioObjectiveBinding GetObjectiveBinding(string objectiveId) { return m_ObjectiveBindings.Get(objectiveId); }
	array<ref TMWF_ScenarioDirective> GetPendingDeployments() { return m_PendingDeployments; }

	protected bool Apply(TMWF_ScenarioPlan plan, out string reason)
	{
		reason = string.Empty;
		if (!plan)
		{
			reason = "Scenario plan is null";
			return false;
		}

		foreach (TMWF_ScenarioDirective directive : plan.GetDirectives())
		{
			if (!ApplyDirective(directive, reason))
				return false;
		}

		TMWF_ObjectiveService objectives = m_Context.GetObjectiveService();
		if (objectives)
			objectives.RefreshAll();
		return true;
	}

	protected bool ApplyDirective(TMWF_ScenarioDirective directive, out string reason)
	{
		reason = string.Empty;
		if (!directive)
			return true;
		string type = directive.GetType();

		if (type == "SCENARIO") return ApplyScenario(directive, reason);
		if (type == "MAP") return ApplyMap(directive, reason);
		if (type == "MAPPOINT") return ApplyMapPoint(directive, reason);
		if (type == "RULE") return ApplyRule(directive, reason);
		if (type == "FACTION") return ApplyFaction(directive, reason);
		if (type == "ROLE") return ApplyRole(directive, reason);
		if (type == "OBJECTIVE") return ApplyObjective(directive, reason);
		if (type == "REQUIRES") return ApplyRequirement(directive, reason);
		if (type == "OBJECTIVE_LOCATION") return ApplyObjectiveLocation(directive, reason);
		if (type == "AIPROFILE") return ApplyAIProfile(directive, reason);
		if (type == "DIRECTOR") return ApplyDirector(directive, reason);
		if (type == "ENTITY") return ApplyEntity(directive, reason);

		if (type == "ASSET" || type == "UNRESOLVED_ASSET" || type == "ENCOUNTER" || type == "VICTORY")
		{
			m_PendingDeployments.Insert(directive);
			return true;
		}

		TMWF_Log.Warning("SCENARIO", "Ignoring unknown scenario directive: " + type);
		return true;
	}

	protected bool ApplyScenario(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 6, reason)) return false;
		m_sScenarioId = d.GetField(0);
		m_sScenarioTitle = d.GetField(1);
		m_sScenarioMapId = d.GetField(2);
		if (m_sScenarioId.IsEmpty()) { reason = "SCENARIO id is empty"; return false; }
		return true;
	}

	protected bool ApplyMap(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 1, reason)) return false;
		string mapId = d.GetField(0);
		TMWF_MapService maps = m_Context.GetMapService();
		if (!maps) { reason = "Map service is unavailable"; return false; }
		TMWF_MapDefinition active = maps.GetActive();
		if (active && active.m_sId == mapId) return true;
		TMWF_MapDefinition definition = new TMWF_MapDefinition(mapId, mapId);
		maps.Register(definition);
		if (!maps.Activate(mapId)) { reason = "Unable to activate map definition: " + mapId; return false; }
		return true;
	}

	protected bool ApplyMapPoint(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 3, reason)) return false;
		TMWF_MapService maps = m_Context.GetMapService();
		TMWF_MapDefinition active = maps ? maps.GetActive() : null;
		if (!active) { reason = "MAPPOINT requires an active map"; return false; }
		vector position = TMWF_ScenarioPlanParser.ParseVector(d.GetField(1));
		return active.AddPoint(new TMWF_MapPoint(d.GetField(0), d.GetField(2), position));
	}

	protected bool ApplyRule(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 2, reason)) return false;
		m_Rules.Set(d.GetField(0), d.GetField(1));
		return true;
	}

	protected bool ApplyFaction(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 5, reason)) return false;
		TMWF_FactionService factions = m_Context.GetFactionService();
		if (!factions) { reason = "Faction service is unavailable"; return false; }
		string id = d.GetField(0);
		if (factions.GetFaction(id)) return true;
		bool playable = d.GetField(3).ToInt() != 0;
		return factions.RegisterFaction(new TMWF_FactionDefinition(id, d.GetField(1), d.GetField(2), playable, d.GetField(4).ToInt()));
	}

	protected bool ApplyRole(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 4, reason)) return false;
		TMWF_RoleService roles = m_Context.GetRoleService();
		if (!roles) { reason = "Role service is unavailable"; return false; }
		string id = d.GetField(0);
		if (roles.GetRole(id)) return true;
		return roles.RegisterRole(new TMWF_RoleDefinition(id, d.GetField(1), d.GetField(2).ToInt(), d.GetField(3).ToInt() != 0));
	}

	protected bool ApplyObjective(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 5, reason)) return false;
		TMWF_ObjectiveService objectives = m_Context.GetObjectiveService();
		if (!objectives) { reason = "Objective service is unavailable"; return false; }
		string id = d.GetField(0);
		if (objectives.GetObjective(id)) return true;
		TMWF_Objective objective = new TMWF_Objective(id, ParseObjectiveType(d.GetField(1)), d.GetField(2), d.GetField(3));
		objective.SetState(ParseObjectiveState(d.GetField(4)));
		return objectives.RegisterObjective(objective);
	}

	protected bool ApplyRequirement(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 2, reason)) return false;
		TMWF_ObjectiveService objectives = m_Context.GetObjectiveService();
		TMWF_Objective objective = objectives ? objectives.GetObjective(d.GetField(0)) : null;
		if (!objective) { reason = "REQUIRES references unknown objective: " + d.GetField(0); return false; }
		objective.AddPrerequisite(d.GetField(1));
		return true;
	}

	protected bool ApplyObjectiveLocation(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 3, reason)) return false;
		string id = d.GetField(0);
		m_ObjectiveBindings.Set(id, new TMWF_ScenarioObjectiveBinding(id, TMWF_ScenarioPlanParser.ParseVector(d.GetField(1)), d.GetField(2).ToFloat()));
		return true;
	}

	protected bool ApplyAIProfile(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 4, reason)) return false;
		TMWF_AIService ai = m_Context.GetAIService();
		if (!ai) { reason = "AI service is unavailable"; return false; }
		ai.RegisterProfile(new TMWF_AIProfile(d.GetField(0), d.GetField(1), d.GetField(2).ToInt(), d.GetField(3)));
		return true;
	}

	protected bool ApplyDirector(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 5, reason)) return false;
		TMWF_DirectorService director = m_Context.GetDirectorService();
		if (!director) { reason = "Director service is unavailable"; return false; }
		director.RegisterEvent(new TMWF_DirectorEventDefinition(d.GetField(0), d.GetField(1).ToInt(), d.GetField(2).ToInt(), d.GetField(3).ToInt(), d.GetField(4).ToFloat()));
		return true;
	}


	protected bool ApplyEntity(TMWF_ScenarioDirective d, out string reason)
	{
		if (!RequireFields(d, 4, reason)) return false;
		TMWF_FrameworkConfig cfg = m_Context.GetConfig();
		if (!cfg || !cfg.m_bSpawnResolvedPromptEntities)
		{
			m_PendingDeployments.Insert(d);
			return true;
		}

		if (Replication.IsRunning() && !Replication.IsServer())
		{
			reason = "ENTITY runtime spawning is authority-only";
			return false;
		}

		ResourceName resourceName = d.GetField(1);
		vector position = TMWF_ScenarioPlanParser.ParseVector(d.GetField(2));
		vector angles = TMWF_ScenarioPlanParser.ParseVector(d.GetField(3));
		IEntity entity = TMWF_ScenarioEntitySpawner.Spawn(d.GetField(0), resourceName, position, angles, reason);
		return entity != null;
	}

	protected bool RequireFields(TMWF_ScenarioDirective directive, int count, out string reason)
	{
		if (directive.GetFieldCount() >= count) return true;
		reason = directive.GetType() + " requires at least " + count.ToString() + " fields";
		return false;
	}

	protected TMWF_EObjectiveType ParseObjectiveType(string value)
	{
		if (value == "CAPTURE") return TMWF_EObjectiveType.CAPTURE;
		if (value == "ATTACK_DEFEND") return TMWF_EObjectiveType.ATTACK_DEFEND;
		if (value == "DESTROY") return TMWF_EObjectiveType.DESTROY;
		if (value == "ESCORT") return TMWF_EObjectiveType.ESCORT;
		if (value == "RETRIEVE") return TMWF_EObjectiveType.RETRIEVE;
		if (value == "HOLD") return TMWF_EObjectiveType.HOLD;
		if (value == "SEARCH") return TMWF_EObjectiveType.SEARCH;
		if (value == "RESCUE") return TMWF_EObjectiveType.RESCUE;
		if (value == "CONVOY") return TMWF_EObjectiveType.CONVOY;
		return TMWF_EObjectiveType.CUSTOM;
	}

	protected TMWF_EObjectiveState ParseObjectiveState(string value)
	{
		if (value == "AVAILABLE") return TMWF_EObjectiveState.AVAILABLE;
		if (value == "ACTIVE") return TMWF_EObjectiveState.ACTIVE;
		if (value == "COMPLETED") return TMWF_EObjectiveState.COMPLETED;
		if (value == "FAILED") return TMWF_EObjectiveState.FAILED;
		return TMWF_EObjectiveState.LOCKED;
	}
}
