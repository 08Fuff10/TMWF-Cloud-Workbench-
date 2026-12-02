class TMWF_Objective
{
	protected string m_Id;
	protected string m_TitleKey;
	protected string m_OwningFactionId;
	protected TMWF_EObjectiveType m_Type;
	protected TMWF_EObjectiveState m_State = TMWF_EObjectiveState.LOCKED;
	protected float m_fProgress;
	protected ref array<string> m_Prerequisites = {};

	void TMWF_Objective(string id, TMWF_EObjectiveType type, string titleKey, string owningFactionId = string.Empty)
	{ m_Id = id; m_Type = type; m_TitleKey = titleKey; m_OwningFactionId = owningFactionId; }
	string GetId() { return m_Id; }
	string GetTitleKey() { return m_TitleKey; }
	string GetOwningFactionId() { return m_OwningFactionId; }
	TMWF_EObjectiveType GetType() { return m_Type; }
	TMWF_EObjectiveState GetState() { return m_State; }
	float GetProgress() { return m_fProgress; }
	array<string> GetPrerequisites() { return m_Prerequisites; }
	void AddPrerequisite(string id) { if (!id.IsEmpty() && !m_Prerequisites.Contains(id)) m_Prerequisites.Insert(id); }
	void SetState(TMWF_EObjectiveState state) { m_State = state; }
	void SetProgress(float progress) { if (progress < 0) progress = 0; if (progress > 1) progress = 1; m_fProgress = progress; }
}
