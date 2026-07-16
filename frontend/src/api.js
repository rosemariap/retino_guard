import axios from 'axios';

const client = axios.create({
  baseURL: 'http://localhost:8000',
  headers: {
    'Content-Type': 'multipart/form-data',
  },
});

export async function analyzeImage(file) {
  const formData = new FormData();
  formData.append('image', file);
  const response = await client.post('/analyze', formData);
  return response.data;
}
