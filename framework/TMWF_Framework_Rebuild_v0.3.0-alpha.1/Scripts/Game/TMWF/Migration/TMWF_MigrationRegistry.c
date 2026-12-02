class TMWF_MigrationRegistry
{
	protected ref array<ref TMWF_MigrationStep> m_Steps = new array<ref TMWF_MigrationStep>();

	void Register(TMWF_MigrationStep step) { if (step) m_Steps.Insert(step); }
	bool Migrate(TMWF_PersistentState state, int targetVersion)
	{
		if (!state) return false;
		while (state.m_iSaveVersion < targetVersion)
		{
			bool advanced;
			foreach (TMWF_MigrationStep step : m_Steps)
			{
				if (step.m_iFromVersion != state.m_iSaveVersion) continue;
				if (!step.Apply(state)) return false;
				state.m_iSaveVersion = step.m_iToVersion;
				advanced = true;
				break;
			}
			if (!advanced) return false;
		}
		return state.m_iSaveVersion == targetVersion;
	}
}
