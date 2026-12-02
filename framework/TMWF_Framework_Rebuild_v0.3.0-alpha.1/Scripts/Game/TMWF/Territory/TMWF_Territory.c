class TMWF_Territory
{
	protected string m_Id;
	protected string m_OwnerFactionId;
	protected vector m_Center;
	protected float m_fRadius;
	protected float m_fStrategicValue;
	protected float m_fCaptureProgress;
	protected string m_ContestingFactionId;
	protected string m_SupplyAccountId;

	void TMWF_Territory(string id, vector center, float radius, string ownerFactionId = string.Empty, float strategicValue = 1.0)
	{ m_Id = id; m_Center = center; m_fRadius = radius; m_OwnerFactionId = ownerFactionId; m_fStrategicValue = strategicValue; m_SupplyAccountId = "TERRITORY:" + id; }
	string GetId() { return m_Id; }
	string GetOwnerFactionId() { return m_OwnerFactionId; }
	void SetOwnerFactionId(string id) { m_OwnerFactionId = id; }
	vector GetCenter() { return m_Center; }
	float GetRadius() { return m_fRadius; }
	float GetStrategicValue() { return m_fStrategicValue; }
	float GetCaptureProgress() { return m_fCaptureProgress; }
	void SetCaptureProgress(float value) { if (value < 0) value = 0; if (value > 1) value = 1; m_fCaptureProgress = value; }
	string GetContestingFactionId() { return m_ContestingFactionId; }
	void SetContestingFactionId(string id) { m_ContestingFactionId = id; }
	string GetSupplyAccountId() { return m_SupplyAccountId; }
}
