class TMWF_DirectorEventDefinition
{
	protected string m_Id;
	protected int m_iMinimumPlayers;
	protected int m_iCooldownSeconds;
	protected int m_iAIBudgetCost;
	protected float m_fWeight;
	void TMWF_DirectorEventDefinition(string id, int minimumPlayers = 1, int cooldownSeconds = 300, int aiBudgetCost = 0, float weight = 1.0) { m_Id = id; m_iMinimumPlayers = minimumPlayers; m_iCooldownSeconds = cooldownSeconds; m_iAIBudgetCost = aiBudgetCost; m_fWeight = weight; }
	string GetId() { return m_Id; }
	int GetMinimumPlayers() { return m_iMinimumPlayers; }
	int GetCooldownSeconds() { return m_iCooldownSeconds; }
	int GetAIBudgetCost() { return m_iAIBudgetCost; }
	float GetWeight() { return m_fWeight; }
}
