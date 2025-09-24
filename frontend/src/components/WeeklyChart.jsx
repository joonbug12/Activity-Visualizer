import { useState } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

const WeeklyChart = ({ data }) => {
  const [timeRange, setTimeRange] = useState('weeks');
  
  // Filter data based on time range
  const filteredData = data.filter(item => {
    const weekStart = new Date(item.week_start);
    const now = new Date();
    
    if (timeRange === 'weeks') {
      return weekStart > new Date(now - 12 * 7 * 24 * 60 * 60 * 1000);
    } else if (timeRange === 'months') {
      return weekStart > new Date(now - 12 * 30 * 24 * 60 * 60 * 1000);
    } else {
      return weekStart > new Date(now - 6 * 365 * 24 * 60 * 60 * 1000);
    }
  });
  
  const chartData = {
    labels: filteredData.map(item => {
      const date = new Date(item.week_start);
      return timeRange === 'years' 
        ? `${date.getFullYear()}`
        : `${date.toLocaleDateString()}`;
    }),
    datasets: [
      {
        label: 'Distance (miles)',
        data: filteredData.map(item => (item.total_distance / 1609.34).toFixed(1)),
        backgroundColor: 'rgba(53, 162, 235, 0.5)',
      },
    ],
  };
  
  const options = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: `Running Distance by ${timeRange.charAt(0).toUpperCase() + timeRange.slice(1)}`,
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        title: {
          display: true,
          text: 'Distance (miles)'
        }
      }
    }
  };

  if (data.length === 0) {
    return (
      <div className="chart-container">
        <h2>Weekly Distance Chart</h2>
        <p>No data available. Click "Add Most Recent Activities" to import your runs.</p>
      </div>
    );
  }

  return (
    <div className="chart-container">
      <div className="chart-controls">
        <select 
          value={timeRange} 
          onChange={(e) => setTimeRange(e.target.value)}
        >
          <option value="weeks">Last 12 Weeks</option>
          <option value="months">Last 12 Months</option>
          <option value="years">Last 6 Years</option>
        </select>
      </div>
      <Bar data={chartData} options={options} />
    </div>
  );
};

export default WeeklyChart;