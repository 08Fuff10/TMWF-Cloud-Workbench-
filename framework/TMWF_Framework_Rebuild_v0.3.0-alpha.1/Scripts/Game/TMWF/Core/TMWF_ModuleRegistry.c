class TMWF_ModuleRegistry
{
	protected ref map<string, ref TMWF_Module> m_mModules = new map<string, ref TMWF_Module>();
	protected ref array<ref TMWF_Module> m_aRegistrationOrder = {};
	protected ref array<ref TMWF_Module> m_aResolvedOrder = {};

	bool Register(TMWF_Module module)
	{
		if (!module)
		{
			TMWF_Log.Error("MODULES", "Cannot register a null module");
			return false;
		}

		string id = module.GetId();
		if (id.IsEmpty())
		{
			TMWF_Log.Error("MODULES", "Cannot register a module with an empty id");
			return false;
		}

		if (m_mModules.Contains(id))
		{
			TMWF_Log.Error("MODULES", "Duplicate module id: " + id);
			return false;
		}

		m_mModules.Insert(id, module);
		m_aRegistrationOrder.Insert(module);
		return true;
	}

	TMWF_Module Get(string id)
	{
		return m_mModules.Get(id);
	}

	bool ResolveOrder()
	{
		m_aResolvedOrder.Clear();
		ref map<string, int> marks = new map<string, int>();

		foreach (TMWF_Module module : m_aRegistrationOrder)
		{
			if (!Visit(module.GetId(), marks))
			{
				m_aResolvedOrder.Clear();
				return false;
			}
		}

		return true;
	}

	bool InitializeAll(TMWF_FrameworkContext context)
	{
		if (!ResolveOrder())
			return false;

		foreach (TMWF_Module module : m_aResolvedOrder)
		{
			if (!module.Initialize(context))
			{
				TMWF_Log.Error("MODULES", "Initialization failed: " + module.GetId());
				ShutdownAll();
				return false;
			}
		}

		return true;
	}

	bool StartAll()
	{
		foreach (TMWF_Module module : m_aResolvedOrder)
		{
			if (!module.Start())
			{
				TMWF_Log.Error("MODULES", "Start failed: " + module.GetId());
				StopAll();
				return false;
			}
		}

		return true;
	}

	void StopAll()
	{
		for (int i = m_aResolvedOrder.Count() - 1; i >= 0; i--)
		{
			TMWF_Module module = m_aResolvedOrder[i];
			if (module)
				module.Stop();
		}
	}

	void ShutdownAll()
	{
		StopAll();

		for (int i = m_aResolvedOrder.Count() - 1; i >= 0; i--)
		{
			TMWF_Module module = m_aResolvedOrder[i];
			if (module)
				module.Shutdown();
		}

		m_aResolvedOrder.Clear();
	}

	protected bool Visit(string id, map<string, int> marks)
	{
		int mark = marks.Get(id);
		if (mark == 2)
			return true;

		if (mark == 1)
		{
			TMWF_Log.Error("MODULES", "Circular module dependency detected at: " + id);
			return false;
		}

		TMWF_Module module = m_mModules.Get(id);
		if (!module)
		{
			TMWF_Log.Error("MODULES", "Missing module dependency: " + id);
			return false;
		}

		marks.Set(id, 1);
		array<string> requiredModules = {};
		module.GetRequiredModules(requiredModules);

		foreach (string requiredId : requiredModules)
		{
			if (!m_mModules.Contains(requiredId))
			{
				TMWF_Log.Error("MODULES", "Module " + id + " requires missing module " + requiredId);
				return false;
			}

			if (!Visit(requiredId, marks))
				return false;
		}

		marks.Set(id, 2);
		m_aResolvedOrder.Insert(module);
		return true;
	}
}
