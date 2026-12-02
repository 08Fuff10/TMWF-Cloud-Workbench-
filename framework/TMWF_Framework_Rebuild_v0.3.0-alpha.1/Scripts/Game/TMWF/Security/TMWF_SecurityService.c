class TMWF_SecurityService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;

	override string GetId() { return "Security"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; return true; }
	override void Shutdown() { m_Context = null; }

	bool IsAuthority()
	{
		return !Replication.IsRunning() || Replication.IsServer();
	}
	bool ValidatePlayerId(int playerId)
	{
		if (playerId <= 0) return false;
		PlayerManager manager = GetGame().GetPlayerManager();
		return manager && !manager.GetPlayerName(playerId).IsEmpty();
	}
	bool CanMutatePlayerState(int playerId)
	{
		return IsAuthority() && ValidatePlayerId(playerId);
	}
	bool ValidateText(string value, int maxLength = 128)
	{
		if (value.IsEmpty()) return false;
		return value.Length() <= maxLength;
	}
}
