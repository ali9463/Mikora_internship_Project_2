import axios from 'axios';
const api = axios.create({baseURL: import.meta.env.Vite_url || 'https://pandas-g2gy.onrender.com/api', timeout: 120000});
export default api;
