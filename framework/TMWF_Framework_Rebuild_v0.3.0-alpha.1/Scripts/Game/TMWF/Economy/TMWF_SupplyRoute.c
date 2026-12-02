class TMWF_SupplyRoute
{
	protected string m_Id;
	protected string m_SourceAccountId;
	protected string m_TargetAccountId;
	protected int m_iCapacityPerTick;
	protected bool m_bEnabled = true;
	void TMWF_SupplyRoute(string id, string sourceAccountId, string targetAccountId, int capacityPerTick)
	{ m_Id = id; m_SourceAccountId = sourceAccountId; m_TargetAccountId = targetAccountId; m_iCapacityPerTick = capacityPerTick; }
	string GetId() { return m_Id; }
	string GetSourceAccountId() { return m_SourceAccountId; }
	string GetTargetAccountId() { return m_TargetAccountId; }
	int GetCapacityPerTick() { return m_iCapacityPerTick; }
	bool IsEnabled() { return m_bEnabled; }
	void SetEnabled(bool enabled) { m_bEnabled = enabled; }
}
