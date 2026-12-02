class TMWF_ServiceRegistry
{
	protected ref map<string, ref TMWF_Service> m_mServices = new map<string, ref TMWF_Service>();
	protected ref array<ref TMWF_Service> m_aRegistrationOrder = {};
	protected ref array<ref TMWF_Service> m_aInitializationOrder = {};

	bool Register(TMWF_Service service)
	{
		if (!service)
		{
			TMWF_Log.Error("SERVICES", "Cannot register a null service");
			return false;
		}

		string id = service.GetId();
		if (id.IsEmpty())
		{
			TMWF_Log.Error("SERVICES", "Cannot register a service with an empty id");
			return false;
		}

		if (m_mServices.Contains(id))
		{
			TMWF_Log.Error("SERVICES", "Duplicate service id: " + id);
			return false;
		}

		m_mServices.Insert(id, service);
		m_aRegistrationOrder.Insert(service);
		return true;
	}

	TMWF_Service Get(string id)
	{
		return m_mServices.Get(id);
	}

	bool Has(string id)
	{
		return m_mServices.Contains(id);
	}

	int Count()
	{
		return m_mServices.Count();
	}

	bool InitializeAll(TMWF_FrameworkContext context)
	{
		m_aInitializationOrder.Clear();

		foreach (TMWF_Service service : m_aRegistrationOrder)
		{
			string id = service.GetId();
			if (!service.Initialize(context))
			{
				TMWF_Log.Error("SERVICES", "Initialization failed: " + id);
				ShutdownAll();
				return false;
			}

			m_aInitializationOrder.Insert(service);
			TMWF_Log.Debug("SERVICES", "Initialized: " + id);
		}

		return true;
	}

	void ShutdownAll()
	{
		for (int i = m_aInitializationOrder.Count() - 1; i >= 0; i--)
		{
			TMWF_Service service = m_aInitializationOrder[i];
			if (service)
				service.Shutdown();
		}

		m_aInitializationOrder.Clear();
	}

	void Clear()
	{
		ShutdownAll();
		m_mServices.Clear();
		m_aRegistrationOrder.Clear();
	}
}
