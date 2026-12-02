class TMWF_RpcRateState
{
	float m_fTokens;
	int m_iLastTick;

	void TMWF_RpcRateState(float initialTokens, int tick)
	{
		m_fTokens = initialTokens;
		m_iLastTick = tick;
	}
}
