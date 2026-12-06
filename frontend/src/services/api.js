
const API_BASE_URL = "http://127.0.0.1:8000";

export async function getProjects() {
  const response = await fetch(`${API_BASE_URL}/api/projects/`);

  if (!response.ok) {
    throw new Error("Failed to fetch projects");
  }

  return response.json();
}

export async function registerProject(repositoryUrl, requirement) {
  const response = await fetch(`${API_BASE_URL}/api/projects/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      repository_url: repositoryUrl,
      requirement: requirement,
    }),
  });

  if (!response.ok) {
    throw new Error("Failed to register project");
  }

  return response.json();
}
