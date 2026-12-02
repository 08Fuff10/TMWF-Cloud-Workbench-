class TMWF_Squad
{
	protected string m_Id;
	protected string m_FactionId;
	protected int m_iLeaderPlayerId;
	protected ref array<int> m_Members = {};

	void TMWF_Squad(string id, string factionId, int leaderPlayerId)
	{ m_Id = id; m_FactionId = factionId; m_iLeaderPlayerId = leaderPlayerId; if (leaderPlayerId > 0) m_Members.Insert(leaderPlayerId); }
	string GetId() { return m_Id; }
	string GetFactionId() { return m_FactionId; }
	int GetLeaderPlayerId() { return m_iLeaderPlayerId; }
	void SetLeaderPlayerId(int playerId) { if (Contains(playerId)) m_iLeaderPlayerId = playerId; }
	bool Contains(int playerId) { return m_Members.Contains(playerId); }
	int Count() { return m_Members.Count(); }
	array<int> GetMembers() { return m_Members; }
	bool Add(int playerId) { if (playerId <= 0 || Contains(playerId)) return false; m_Members.Insert(playerId); return true; }
	bool Remove(int playerId) { int i = m_Members.Find(playerId); if (i < 0) return false; m_Members.Remove(i); if (m_iLeaderPlayerId == playerId) m_iLeaderPlayerId = m_Members.Count() > 0 ? m_Members[0] : 0; return true; }
}
