class TMWF_Module
{
	protected TMWF_EModuleState m_eState = TMWF_EModuleState.REGISTERED;
	protected TMWF_FrameworkContext m_Context;

	string GetId()
	{
		return string.Empty;
	}

	void GetRequiredModules(out array<string> requiredModules)
	{
		requiredModules.Clear();
	}

	bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context;
		SetState(TMWF_EModuleState.INITIALIZED);
		return true;
	}

	bool Start()
	{
		SetState(TMWF_EModuleState.RUNNING);
		return true;
	}

	void Stop()
	{
		if (m_eState == TMWF_EModuleState.RUNNING)
			SetState(TMWF_EModuleState.STOPPED);
	}

	void Shutdown()
	{
		SetState(TMWF_EModuleState.STOPPED);
		m_Context = null;
	}

	TMWF_EModuleState GetState()
	{
		return m_eState;
	}

	protected void SetFailed()
	{
		SetState(TMWF_EModuleState.FAILED);
	}

	protected void SetState(TMWF_EModuleState state)
	{
		if (m_eState == state)
			return;

		TMWF_EModuleState previousState = m_eState;
		m_eState = state;

		if (!m_Context)
			return;

		TMWF_EventService events = m_Context.GetEvents();
		if (events)
			events.PublishModuleStateChanged(GetId(), previousState, state);
	}
}
