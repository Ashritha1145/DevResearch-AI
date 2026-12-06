
import { useEffect, useState } from "react";
import { getProjects, registerProject } from "./services/api";

const agents = [
  {
    name: "Repository Curator",
    role: "Repository analysis and context retrieval",
    icon: "📚",
    status: "Awaiting repository",
  },
  {
    name: "Research Planner",
    role: "Issue investigation and task planning",
    icon: "🧠",
    status: "Awaiting task",
  },
  {
    name: "Code Executor",
    role: "Candidate patch generation",
    icon: "⚙️",
    status: "Idle",
  },
  {
    name: "Solution Evaluator",
    role: "Testing and verification",
    icon: "🔬",
    status: "Idle",
  },
];

function App() {
  const [repository, setRepository] = useState("");
  const [requirement, setRequirement] = useState("");
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Load registered projects from the backend
  const loadProjects = async () => {
    try {
      setError("");
      const data = await getProjects();
      setProjects(data.projects || []);
    } catch (err) {
      setError("Could not connect to the backend. Check whether FastAPI is running.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProjects();
  }, []);

  // Register a new research project
  const handleStart = async () => {
    setError("");
    setSuccess("");

    if (!repository.trim() || !requirement.trim()) {
      setError("Enter both a GitHub repository URL and an engineering requirement.");
      return;
    }

    if (!/^https:\/\/github\.com\/[^/]+\/[^/]+\/?$/.test(repository.trim())) {
      setError("Enter a valid public GitHub repository URL.");
      return;
    }

    try {
      setSubmitting(true);

      const data = await registerProject(
        repository.trim(),
        requirement.trim()
      );

      setSuccess(data.message || "Research project registered successfully.");

      setRepository("");
      setRequirement("");

      await loadProjects();
    } catch (err) {
      setError(err.message || "Project registration failed.");
      console.error(err);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#080b14] text-slate-100">
      <div className="flex min-h-screen">

        {/* Sidebar */}
        <aside className="hidden w-64 shrink-0 border-r border-slate-800 bg-[#0c1120] p-6 md:flex md:flex-col">
          <div className="mb-10">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-600 text-xl font-bold">
                D
              </div>
              <div>
                <h1 className="text-lg font-bold">DevResearch AI</h1>
                <p className="text-xs text-slate-500">Engineering Intelligence</p>
              </div>
            </div>
          </div>

          <p className="mb-3 text-xs font-semibold uppercase tracking-widest text-slate-500">
            Workspace
          </p>

          <nav className="space-y-2">
            <div className="rounded-lg bg-violet-600/15 px-4 py-3 text-sm font-medium text-violet-300">
              ◈ Overview
            </div>
            <div className="rounded-lg px-4 py-3 text-sm text-slate-400">
              ◫ Repository Analysis
            </div>
            <div className="rounded-lg px-4 py-3 text-sm text-slate-400">
              ⬡ Research Agents
            </div>
            <div className="rounded-lg px-4 py-3 text-sm text-slate-400">
              ⌘ Verification Lab
            </div>
            <div className="rounded-lg px-4 py-3 text-sm text-slate-400">
              ▤ Experiments
            </div>
          </nav>

          <div className="mt-auto rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-sm font-semibold">System Status</p>
            <div className="mt-3 flex items-center gap-2 text-xs text-emerald-400">
              <span className="h-2 w-2 rounded-full bg-emerald-400" />
              Frontend running
            </div>
            <p className="mt-2 text-xs text-slate-500">
              Connected to FastAPI backend.
            </p>
          </div>
        </aside>

        {/* Main content */}
        <main className="min-w-0 flex-1 p-5 md:p-9">

          {/* Header */}
          <header className="mb-9 flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-sm text-slate-500">Workspace / Overview</p>
              <h2 className="mt-2 text-2xl font-bold md:text-3xl">
                Engineering Research Dashboard
              </h2>
              <p className="mt-2 text-sm text-slate-400">
                Investigate repositories. Generate solutions. Verify with evidence.
              </p>
            </div>

            <div className="rounded-full border border-slate-700 px-4 py-2 text-xs text-slate-300">
              ● Development Environment
            </div>
          </header>

          {/* Metrics */}
          <section className="mb-8 grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {[
              ["Repositories", loading ? "..." : String(projects.length).padStart(2, "0"), "Connected projects"],
              ["Research Agents", "04", "Configured agents"],
              ["Experiments", "00", "Runs completed"],
              ["Verified Solutions", "00", "Tests not yet executed"],
            ].map(([label, value, description]) => (
              <div
                key={label}
                className="rounded-xl border border-slate-800 bg-[#101727] p-5"
              >
                <p className="text-sm text-slate-400">{label}</p>
                <h3 className="my-3 text-3xl font-bold">{value}</h3>
                <p className="text-xs text-slate-500">{description}</p>
              </div>
            ))}
          </section>

          {/* Repository registration */}
          <section className="mb-8 rounded-2xl border border-slate-800 bg-[#101727] p-6 md:p-8">
            <div className="mb-6">
              <p className="text-sm font-semibold text-violet-400">
                NEW RESEARCH PROJECT
              </p>
              <h3 className="mt-2 text-xl font-bold">
                Start an Engineering Investigation
              </h3>
              <p className="mt-2 text-sm text-slate-400">
                Connect a GitHub repository and describe the engineering problem
                you want to investigate.
              </p>
            </div>

            <div className="space-y-5">
              <div>
                <label className="mb-2 block text-sm font-medium">
                  GitHub Repository URL
                </label>
                <input
                  value={repository}
                  onChange={(e) => setRepository(e.target.value)}
                  placeholder="https://github.com/username/repository"
                  className="w-full rounded-lg border border-slate-700 bg-[#080e1b] px-4 py-3 text-sm outline-none transition focus:border-violet-500"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium">
                  Engineering Requirement
                </label>
                <textarea
                  value={requirement}
                  onChange={(e) => setRequirement(e.target.value)}
                  rows={4}
                  placeholder="Example: Investigate why the authentication API returns an incorrect response and propose a verified fix..."
                  className="w-full resize-y rounded-lg border border-slate-700 bg-[#080e1b] px-4 py-3 text-sm outline-none transition focus:border-violet-500"
                />
              </div>

              <button
                onClick={handleStart}
                disabled={submitting}
                className="rounded-lg bg-violet-600 px-6 py-3 text-sm font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {submitting ? "Registering..." : "+ Register Research Project"}
              </button>
            </div>

            {error && (
              <div className="mt-6 rounded-lg border border-red-700/50 bg-red-500/10 p-4 text-sm text-red-400">
                {error}
              </div>
            )}

            {success && (
              <div className="mt-6 rounded-lg border border-emerald-700/50 bg-emerald-500/10 p-4 text-sm text-emerald-400">
                {success}
              </div>
            )}
          </section>

          {/* Registered repositories */}
          <section className="mb-8">
            <div className="mb-5 flex items-center justify-between">
              <div>
                <h3 className="text-xl font-bold">Connected Repositories</h3>
                <p className="mt-1 text-sm text-slate-400">
                  Projects retrieved from the backend.
                </p>
              </div>

              <button
                onClick={loadProjects}
                className="rounded-lg border border-slate-700 px-4 py-2 text-xs text-slate-300 hover:border-violet-500"
              >
                Refresh
              </button>
            </div>

            {loading ? (
              <p className="rounded-xl border border-slate-800 bg-[#101727] p-5 text-sm text-slate-400">
                Loading repositories...
              </p>
            ) : projects.length === 0 ? (
              <p className="rounded-xl border border-slate-800 bg-[#101727] p-5 text-sm text-slate-400">
                No repositories registered yet.
              </p>
            ) : (
              <div className="space-y-3">
                {projects.map((item) => (
                  <div
                    key={item.id}
                    className="rounded-xl border border-slate-800 bg-[#101727] p-5"
                  >
                    <p className="break-all font-semibold text-violet-300">
                      {item.repository_url}
                    </p>
                    <p className="mt-2 text-sm text-slate-400">
                      {item.requirement}
                    </p>
                    <p className="mt-3 text-xs text-emerald-400">
                      Status: {item.status}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </section>

          {/* Agent section */}
          <section className="mb-8">
            <div className="mb-5">
              <h3 className="text-xl font-bold">Research Agent Pipeline</h3>
              <p className="mt-1 text-sm text-slate-400">
                Four specialized agents for evidence-based software engineering.
              </p>
            </div>

            <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
              {agents.map((agent, index) => (
                <div
                  key={agent.name}
                  className="rounded-xl border border-slate-800 bg-[#101727] p-5"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex gap-4">
                      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-violet-500/10 text-2xl">
                        {agent.icon}
                      </div>
                      <div>
                        <h4 className="font-semibold">
                          {index + 1}. {agent.name}
                        </h4>
                        <p className="mt-1 text-xs text-slate-400">
                          {agent.role}
                        </p>
                      </div>
                    </div>
                    <span className="rounded-full bg-slate-800 px-3 py-1 text-xs text-slate-400">
                      Idle
                    </span>
                  </div>
                  <p className="mt-5 border-t border-slate-800 pt-3 text-xs text-slate-500">
                    {agent.status}
                  </p>
                </div>
              ))}
            </div>
          </section>

          {/* Verification */}
          <section className="rounded-xl border border-slate-800 bg-[#101727] p-6">
            <h3 className="text-lg font-bold">Verification Laboratory</h3>
            <p className="mt-2 text-sm text-slate-400">
              Candidate solutions will be evaluated through automated tests,
              regression checks, and measurable experiment results.
            </p>

            <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-3">
              {["Test Execution", "Regression Analysis", "Evidence Reports"].map(
                (item) => (
                  <div
                    key={item}
                    className="rounded-lg border border-slate-800 bg-[#080e1b] p-4 text-sm text-slate-300"
                  >
                    ◇ {item}
                    <p className="mt-2 text-xs text-slate-500">
                      Not started
                    </p>
                  </div>
                )
              )}
            </div>
          </section>

          <footer className="mt-8 text-center text-xs text-slate-600">
            DevResearch AI · Autonomous Enterprise Software Engineering & Verification Platform
          </footer>
        </main>
      </div>
    </div>
  );
}

export default App;
