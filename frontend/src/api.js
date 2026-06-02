const API_BASE_URL = 'http://localhost:8002';

export const queryAgent = async (question) => {
  const response = await fetch(`${API_BASE_URL}/query`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ question }),
  });
  if (!response.ok) {
    const errorData = await response.json();
    throw new Error(errorData.detail || 'Failed to query agent');
  }
  return response.json();
};

export const ingestText = async (text) => {
  const response = await fetch(`${API_BASE_URL}/ingest`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ text }),
  });
  if (!response.ok) {
    const errorData = await response.json();
    throw new Error(errorData.detail || 'Failed to ingest text');
  }
  return response.json();
};

export const checkHealth = async () => {
  const response = await fetch(`${API_BASE_URL}/`);
  return response.json();
};
