class TMWF_ObjectiveService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_Objective> m_Objectives = new map<string, ref TMWF_Objective>();
	protected bool m_bEnabled;

	override string GetId() { return "Objectives"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig(); m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableObjectives; return true; }
	override void Shutdown() { m_Objectives.Clear(); m_Context = null; }

	bool RegisterObjective(TMWF_Objective objective)
	{
		if (!objective || objective.GetId().IsEmpty() || m_Objectives.Contains(objective.GetId())) return false;
		m_Objectives.Insert(objective.GetId(), objective); return true;
	}
	TMWF_Objective GetObjective(string id) { return m_Objectives.Get(id); }

	bool RefreshAvailability(string id)
	{
		TMWF_Objective objective = m_Objectives.Get(id); if (!objective) return false;
		if (objective.GetState() != TMWF_EObjectiveState.LOCKED) return true;
		foreach (string requiredId : objective.GetPrerequisites())
		{
			TMWF_Objective required = m_Objectives.Get(requiredId); if (!required || required.GetState() != TMWF_EObjectiveState.COMPLETED) return false;
		}
		return SetState(objective, TMWF_EObjectiveState.AVAILABLE);
	}

	bool Activate(string id) { TMWF_Objective objective = m_Objectives.Get(id); if (!m_bEnabled || !objective) return false; RefreshAvailability(id); if (objective.GetState() != TMWF_EObjectiveState.AVAILABLE) return false; return SetState(objective, TMWF_EObjectiveState.ACTIVE); }
	bool Complete(string id) { TMWF_Objective objective = m_Objectives.Get(id); if (!objective || objective.GetState() != TMWF_EObjectiveState.ACTIVE) return false; objective.SetProgress(1); bool ok = SetState(objective, TMWF_EObjectiveState.COMPLETED); RefreshAll(); return ok; }
	bool Fail(string id) { TMWF_Objective objective = m_Objectives.Get(id); if (!objective || objective.GetState() == TMWF_EObjectiveState.COMPLETED) return false; return SetState(objective, TMWF_EObjectiveState.FAILED); }
	bool SetProgress(string id, float progress) { TMWF_Objective objective = m_Objectives.Get(id); if (!objective || objective.GetState() != TMWF_EObjectiveState.ACTIVE) return false; objective.SetProgress(progress); if (objective.GetProgress() >= 1) return Complete(id); return true; }

	void RefreshAll() { foreach (string id, TMWF_Objective objective : m_Objectives) RefreshAvailability(id); }

	protected bool SetState(TMWF_Objective objective, TMWF_EObjectiveState state)
	{
		TMWF_EObjectiveState previous = objective.GetState(); if (previous == state) return true; objective.SetState(state);
		TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishObjectiveStateChanged(objective.GetId(), previous, state); return true;
	}
}
