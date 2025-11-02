import { Cloud, CloudRain, Sun, CloudDrizzle, Wind } from 'lucide-react';

interface WeatherWidgetProps {
  weather: {
    date: string;
    temperature: number;
    temp_min: number;
    temp_max: number;
    condition: string;
    humidity: number;
    wind_speed: number;
    clothing?: {
      suggestions?: {
        essentials?: string[];
        accessories?: string[];
      };
    };
  };
  compact?: boolean;
}

const WeatherWidget: React.FC<WeatherWidgetProps> = ({ weather, compact = false }) => {
  const getWeatherIcon = (condition: string) => {
    const cond = condition.toLowerCase();
    if (cond.includes('rain')) return CloudRain;
    if (cond.includes('cloud')) return Cloud;
    if (cond.includes('drizzle')) return CloudDrizzle;
    return Sun;
  };

  const getWeatherColor = (condition: string) => {
    const cond = condition.toLowerCase();
    if (cond.includes('rain')) return 'from-blue-400 to-blue-600';
    if (cond.includes('cloud')) return 'from-gray-400 to-gray-600';
    return 'from-yellow-400 to-orange-500';
  };

  const Icon = getWeatherIcon(weather.condition);
  const colorClass = getWeatherColor(weather.condition);

  if (compact) {
    return (
      <div className="inline-flex items-center space-x-2 bg-white/80 backdrop-blur-sm rounded-full px-3 py-1.5 shadow-sm border border-gray-200">
        <Icon className="h-4 w-4 text-blue-600" />
        <span className="text-sm font-medium text-gray-700">
          {weather.temperature}°C
        </span>
        <span className="text-xs text-gray-500">{weather.condition}</span>
      </div>
    );
  }

  return (
    <div className={`bg-gradient-to-br ${colorClass} rounded-xl p-4 text-white shadow-lg`}>
      <div className="flex items-center justify-between mb-3">
        <div>
          <p className="text-sm opacity-90">{new Date(weather.date).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}</p>
          <p className="text-3xl font-bold">{weather.temperature}°C</p>
        </div>
        <div className="bg-white/20 rounded-full p-3 backdrop-blur-sm">
          <Icon className="h-8 w-8" />
        </div>
      </div>

      <div className="flex justify-between text-sm opacity-90 mb-3">
        <span>High: {weather.temp_max}°</span>
        <span>Low: {weather.temp_min}°</span>
      </div>

      <div className="text-sm font-medium mb-2">{weather.condition}</div>

      <div className="flex items-center space-x-4 text-xs opacity-80">
        <div className="flex items-center space-x-1">
          <Wind className="h-3 w-3" />
          <span>{weather.wind_speed} km/h</span>
        </div>
        <div>
          <span>Humidity: {weather.humidity}%</span>
        </div>
      </div>

      {weather.clothing?.suggestions && (
        <div className="mt-3 pt-3 border-t border-white/20">
          <p className="text-xs font-semibold mb-1">What to Wear:</p>
          <div className="flex flex-wrap gap-1">
            {weather.clothing.suggestions.essentials?.slice(0, 2).map((item, idx) => (
              <span key={idx} className="text-xs bg-white/20 rounded-full px-2 py-0.5">
                {item}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default WeatherWidget;
