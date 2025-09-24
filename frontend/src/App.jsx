import { useState, useEffect } from 'react';
import axios from 'axios';
import WeeklyChart from './components/WeeklyChart';
import TrainingLog from './components/TrainingLog';
import './App.css';

function App() {
  const [view, setView] = useState('home');
  const [activities, setActivities] = useState([]);
  const [weeklyData, setWeeklyData] = useState([]);

  useEffect(() => {
    if (view === 'visualization') {
      fetchData();
    }
  }, [view]);

  const fetchData = async () => {
    try {
      const activitiesResponse = await axios.get('http://localhost:8000/api/activities');
      setActivities(activitiesResponse.data);

      const weeklyResponse = await axios.get('http://localhost:8000/api/weekly_summary');
      setWeeklyData(weeklyResponse.data);
    } catch (error) {
      console.error('Error fetching data:', error);
    }
  };

  const refreshActivities = async () => {
    try {
      await axios.post('http://localhost:8000/api/refresh_activities', {}, {
        withCredentials: true  
      });
      fetchData();
    } catch (error) {
      console.error('Error refreshing activities:', error);
    }
  };

  if (view === 'home') {
    return (
      <div className="app">
        <h1>Welcome to Your Running Log</h1>
        <button onClick={() => setView('visualization')}>
          Go to Activity Visualization
        </button>
      </div>
    );
  }

  return (
    <div className="app">
      <button onClick={() => setView('home')}>Back to Home</button>
      <h1>Activity Visualization</h1>
      <button onClick={refreshActivities} className="refresh-btn">
        Add Most Recent Activities
      </button>

      <WeeklyChart data={weeklyData} />
      <TrainingLog activities={activities} />
    </div>
  );
}

export default App;