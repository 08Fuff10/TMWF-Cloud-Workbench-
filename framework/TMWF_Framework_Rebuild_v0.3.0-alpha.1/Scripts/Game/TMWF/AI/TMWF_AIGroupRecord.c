class TMWF_AIGroupRecord
{
	protected string m_Id;
	protected string m_ProfileId;
	protected int m_iUnits;
	protected vector m_Position;
	protected IEntity m_GroupEntity;
	void TMWF_AIGroupRecord(string id, string profileId, int units, vector position, IEntity groupEntity = null) { m_Id = id; m_ProfileId = profileId; m_iUnits = units; m_Position = position; m_GroupEntity = groupEntity; }
	string GetId() { return m_Id; }
	string GetProfileId() { return m_ProfileId; }
	int GetUnits() { return m_iUnits; }
	vector GetPosition() { return m_Position; }
	IEntity GetGroupEntity() { return m_GroupEntity; }
}
