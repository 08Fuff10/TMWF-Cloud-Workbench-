class TMWF_MedicalService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<int, TMWF_EMedicalState> m_PlayerStates = new map<int, TMWF_EMedicalState>();
	protected ref map<int, int> m_ReviveCounts = new map<int, int>();
	protected bool m_bEnabled;

	override string GetId() { return "Medical"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig(); m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableMedical; return true; }
	override void Shutdown() { m_PlayerStates.Clear(); m_ReviveCounts.Clear(); m_Context = null; }

	TMWF_EMedicalState GetState(int playerId) { return m_PlayerStates.Get(playerId); }
	void SetState(int playerId, TMWF_EMedicalState state) { if (!m_bEnabled || playerId <= 0) return; m_PlayerStates.Set(playerId, state); TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishMedicalStateChanged(playerId, state); }
	void RecordRevive(int medicPlayerId, int patientPlayerId) { if (!m_bEnabled) return; m_ReviveCounts.Set(medicPlayerId, m_ReviveCounts.Get(medicPlayerId) + 1); SetState(patientPlayerId, TMWF_EMedicalState.REVIVED); TMWF_ProgressionService progression = m_Context.GetProgressionService(); if (progression) progression.AddXP(medicPlayerId, 25); }
	int GetReviveCount(int playerId) { return m_ReviveCounts.Get(playerId); }
}
