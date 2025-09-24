const TrainingLog = ({ activities }) => {
    // Group activities by week and sum daily distances
    const groupActivitiesByWeek = () => {
        const weeks = {};

        activities.forEach(activity => {
            const date = new Date(activity.start_date);
            
            // Get the Monday of this week
            const monday = new Date(date);
            const dayOfWeek = date.getDay();
            const diffToMonday = dayOfWeek === 0 ? -6 : 1 - dayOfWeek;
            monday.setDate(date.getDate() + diffToMonday);
            monday.setHours(0, 0, 0, 0); // Normalize to start of day

            const weekKey = monday.toISOString().split('T')[0];
            
            if (!weeks[weekKey]) {
                weeks[weekKey] = {
                    start: new Date(monday),
                    days: Array(7).fill(0) // Initialize with zeros for each day
                };
            }
            
            // Add distance to the appropriate day (0=Monday, 6=Sunday)
            const adjustedDay = dayOfWeek === 0 ? 6 : dayOfWeek - 1;
            weeks[weekKey].days[adjustedDay] += activity.distance;
        });
        
        return weeks;
    };

    const weeklyData = groupActivitiesByWeek();

    // Convert to array and sort by date (newest first)
    const weeksArray = Object.values(weeklyData)
        .sort((a, b) => b.start - a.start);

    // Format distance for display (convert meters to miles)
    const formatDistance = (meters) => {
        const miles = meters / 1609.34;
        return miles % 1 === 0 ? miles.toFixed(0) : miles.toFixed(1);
    };

    //determines if its a high, low, or medium mileage day
    const getMileageClass = (meters) => {
    const miles = meters / 1609.34;
    if (miles === 0) return '';
    if (miles < 6) return 'low-mileage';
    if (miles < 9.5) return 'medium-mileage';
    return 'high-mileage';
};

    // Get the end of the week (Sunday)
    const getWeekEnd = (startDate) => {
        const end = new Date(startDate);
        end.setDate(end.getDate() + 6);
        return end;
    };

    // Day names for the header
    const dayNames = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

    if (weeksArray.length === 0) {
        return (
            <div className="training-log">
                <h2>Training Log</h2>
                <p>No activities found. Click "Add Most Recent Activities" to import your runs.</p>
            </div>
        );
    }

    return (
        <div className="training-log">
            <h2>Training Log</h2>
            <div className="training-log-info">
                <p>Showing total daily mileage. Multiple runs on the same day are combined.</p>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Week</th>
                        {dayNames.map(day => (
                            <th key={day}>{day}</th>
                        ))}
                    </tr>
                </thead>
                <tbody>
                    {weeksArray.map((week, index) => (
                        <tr key={index}>
                            <td className="week-label">
                                {week.start.toLocaleDateString()} - {getWeekEnd(week.start).toLocaleDateString()}
                            </td>
                            {week.days.map((distance, dayIndex) => (
                                <td 
                                    key={dayIndex} 
                                    className={`${distance > 0 ? 'has-activity ' : ''}${getMileageClass(distance)}`}                                    title={distance > 0 ? 
                                        `${formatDistance(distance)} miles on ${dayNames[dayIndex]}` : 
                                        `No activity on ${dayNames[dayIndex]}`
                                    }
                                >
                                    {distance > 0 ? formatDistance(distance) : ''}
                                </td>
                            ))}
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default TrainingLog;