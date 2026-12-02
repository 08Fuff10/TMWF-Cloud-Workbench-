class TMWF_ScenarioPlanParser
{
	static bool Load(string path, out TMWF_ScenarioPlan plan, out string reason)
	{
		plan = null;
		reason = string.Empty;
		FileHandle file = FileIO.OpenFile(path, FileMode.READ);
		if (!file)
		{
			reason = "Cannot open scenario plan: " + path;
			return false;
		}

		string line;
		bool headerRead;
		TMWF_ScenarioPlan parsed = new TMWF_ScenarioPlan();
		while (file.ReadLine(line) >= 0)
		{
			line.TrimInPlace();
			if (line.IsEmpty() || line.StartsWith("#"))
				continue;

			ref array<string> tokens = {};
			line.Split("|", tokens, false);
			if (tokens.Count() < 1)
				continue;

			if (!headerRead)
			{
				if (tokens.Count() != 2 || tokens[0] != "TMWF_PLAN")
				{
					file.Close();
					reason = "Invalid TMWF plan header";
					return false;
				}

				int version = tokens[1].ToInt();
				if (version != TMWF_Version.SCENARIO_PLAN_VERSION)
				{
					file.Close();
					reason = "Unsupported TMWF scenario plan version: " + version.ToString();
					return false;
				}
				parsed.SetVersion(version);
				headerRead = true;
				continue;
			}

			string type = tokens[0];
			ref array<string> fields = {};
			for (int i = 1; i < tokens.Count(); i++)
				fields.Insert(tokens[i]);
			parsed.Add(new TMWF_ScenarioDirective(type, fields));
		}
		file.Close();

		if (!headerRead)
		{
			reason = "Scenario plan is empty";
			return false;
		}

		plan = parsed;
		return true;
	}

	static vector ParseVector(string value)
	{
		string normalized = value;
		normalized.Replace(",", " ");
		return normalized.ToVector();
	}
}
