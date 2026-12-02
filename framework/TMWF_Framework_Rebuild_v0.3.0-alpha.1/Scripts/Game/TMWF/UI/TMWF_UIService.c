class TMWF_UIService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref array<ref TMWF_Notification> m_Queue = new array<ref TMWF_Notification>();

	override string GetId() { return "UI"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; return true; }
	override void Shutdown() { m_Queue.Clear(); m_Context = null; }

	void QueueNotification(int playerId, string localizationKey)
	{
		if (localizationKey.IsEmpty()) return;
		m_Queue.Insert(new TMWF_Notification(playerId, localizationKey));
		TMWF_EventService events = m_Context.GetEvents();
		if (events) events.PublishNotificationQueued(playerId, localizationKey);
	}
	int GetQueuedCount() { return m_Queue.Count(); }
	TMWF_Notification PopNext()
	{
		if (m_Queue.IsEmpty()) return null;
		TMWF_Notification result = m_Queue[0];
		m_Queue.Remove(0);
		return result;
	}
}
