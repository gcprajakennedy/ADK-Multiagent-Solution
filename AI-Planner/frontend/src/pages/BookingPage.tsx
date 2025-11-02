import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import toast from 'react-hot-toast';
import { tripAPI, bookingAPI, paymentAPI } from '../lib/api';
import { useAuth } from '../contexts/AuthContext';
import { Calendar, MapPin, Hotel, Plane, Utensils, Activity as ActivityIcon, Cloud, DollarSign, Users, CheckCircle, Info } from 'lucide-react';
import WeatherWidget from '../components/WeatherWidget';

const BookingPage = () => {
  const { tripId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [trip, setTrip] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const { register, handleSubmit } = useForm();

  useEffect(() => {
    loadTrip();
  }, [tripId]);

  const loadTrip = async () => {
    try {
      const response = await tripAPI.get(tripId!);
      setTrip(response.data.trip);
    } catch (error) {
      toast.error('Failed to load trip');
    }
  };

  const onSubmit = async (data: any) => {
    setLoading(true);
    try {
      // Create booking
      const bookingResponse = await bookingAPI.create({
        trip_id: tripId,
        user_id: user?.uid || 'anonymous', // Use authenticated user ID or anonymous
        travelers: [
          {
            first_name: data.firstName,
            last_name: data.lastName,
            email: data.email,
            phone: data.phone,
            nationality: 'India'
          }
        ],
        items: [],
        total_amount: trip?.total_cost || 0,
        payment_method: data.paymentMethod || 'upi'
      });

      if (bookingResponse.data.success) {
        const bookingId = bookingResponse.data.booking.id;
        
        // Create payment order
        const orderResponse = await paymentAPI.createOrder(bookingId);
        
        // Check if using mock payments (always true in development)
        if (orderResponse.data.is_mock) {
          // Show mock payment processing
          toast.loading('💳 Processing mock payment...', { duration: 2000 });
          
          setTimeout(async () => {
            try {
              // Complete mock payment
              const apiUrl = 'http://localhost:8000'; // Use localhost directly
              await fetch(`${apiUrl}/api/v1/payments/mock-complete?order_id=${orderResponse.data.order_id}&booking_id=${bookingId}&method=${data.paymentMethod || 'upi'}`, {
                method: 'POST'
              });
              
              toast.success('✅ Payment successful! Booking confirmed.');
              
              // Navigate to success page with confetti!
              navigate(`/booking-success/${bookingId}`);
            } catch (err) {
              console.error('Payment error:', err);
              toast.error('Payment simulation failed');
            }
          }, 2500);
        } else {
          // Real Razorpay payment flow would go here
          toast.success('Redirecting to payment gateway...');
          // Would open Razorpay checkout
        }
      }
    } catch (error: any) {
      console.error('Booking error:', error);
      toast.error(error.response?.data?.detail || 'Booking failed');
    } finally {
      setLoading(false);
    }
  };

  if (!trip) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 py-8">
      <div className="container mx-auto px-4">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="bg-white rounded-2xl shadow-xl p-6 mb-6">
            <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">Review & Book Your Trip</h1>
            <p className="text-gray-600">Review all details before confirming your booking</p>
          </div>

          {/* Trip Overview Card */}
          <div className="bg-gradient-to-r from-blue-600 to-indigo-600 rounded-2xl shadow-xl p-8 mb-6 text-white">
            <div className="flex flex-col md:flex-row md:items-center md:justify-between">
              <div className="mb-4 md:mb-0">
                <h2 className="text-3xl font-bold mb-2">{trip.title}</h2>
                <div className="flex flex-wrap gap-4 text-blue-100">
                  <div className="flex items-center space-x-2">
                    <MapPin className="h-5 w-5" />
                    <span>{trip.destination?.name || 'India'}</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Calendar className="h-5 w-5" />
                    <span>{new Date(trip.start_date).toLocaleDateString()} - {new Date(trip.end_date).toLocaleDateString()}</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Users className="h-5 w-5" />
                    <span>{trip.num_travelers || 1} Travelers</span>
                  </div>
                </div>
              </div>
              <div className="text-right">
                <div className="text-blue-100 text-sm mb-1">Total Package Cost</div>
                <div className="text-5xl font-bold">₹{trip.total_cost?.toLocaleString()}</div>
              </div>
            </div>
          </div>

          <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Main Content - Left Side */}
            <div className="lg:col-span-2 space-y-6">
              
              {/* Day-by-Day Itinerary */}
              <div className="bg-white rounded-2xl shadow-xl p-6">
                <h2 className="text-2xl font-bold mb-6 flex items-center">
                  <Calendar className="h-6 w-6 mr-2 text-blue-600" />
                  Your Complete Itinerary
                </h2>
                <div className="space-y-4">
                  {trip.itinerary?.map((day: any, idx: number) => {
                    const dayWeather = trip.weather_forecast?.[idx];
                    return (
                      <div key={idx} className="border-l-4 border-blue-500 pl-4 pb-4 border-b last:border-b-0">
                        <div className="flex justify-between items-start mb-3">
                          <div>
                            <div className="text-xs text-blue-600 font-semibold mb-1">DAY {day.day_number}</div>
                            <h3 className="font-bold text-lg">{day.title}</h3>
                            {day.description && <p className="text-sm text-gray-600 mt-1">{day.description}</p>}
                          </div>
                          {dayWeather && (
                            <div className="ml-4">
                              <WeatherWidget weather={dayWeather} compact={true} />
                            </div>
                          )}
                        </div>
                        
                        {/* Activities */}
                        {day.activities && day.activities.length > 0 && (
                          <div className="mt-3 space-y-2">
                            {day.activities.slice(0, 3).map((activity: any, actIdx: number) => (
                              <div key={actIdx} className="bg-gray-50 rounded-lg p-3 text-sm">
                                <div className="flex items-start justify-between">
                                  <div className="flex items-start space-x-2">
                                    <ActivityIcon className="h-4 w-4 text-blue-600 mt-0.5 flex-shrink-0" />
                                    <div>
                                      <div className="font-semibold">{activity.name}</div>
                                      <div className="text-xs text-gray-600">{activity.duration_minutes} mins</div>
                                    </div>
                                  </div>
                                  <div className="text-blue-600 font-semibold">₹{activity.cost}</div>
                                </div>
                              </div>
                            ))}
                            {day.activities.length > 3 && (
                              <div className="text-xs text-gray-500 text-center">+ {day.activities.length - 3} more activities</div>
                            )}
                          </div>
                        )}
                        
                        {/* Accommodation */}
                        {day.accommodation && (
                          <div className="mt-3 bg-blue-50 rounded-lg p-3 text-sm">
                            <div className="flex items-start space-x-2">
                              <Hotel className="h-4 w-4 text-blue-600 mt-0.5 flex-shrink-0" />
                              <div>
                                <div className="font-semibold text-blue-900">Accommodation</div>
                                <div className="text-gray-700">{day.accommodation}</div>
                              </div>
                            </div>
                          </div>
                        )}
                        
                        {/* Meals */}
                        {day.meals && day.meals.length > 0 && (
                          <div className="mt-2 flex items-center space-x-2 text-sm text-gray-600">
                            <Utensils className="h-4 w-4" />
                            <span>{day.meals.join(', ')}</span>
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Services Included */}
              <div className="bg-white rounded-2xl shadow-xl p-6">
                <h2 className="text-2xl font-bold mb-6 flex items-center">
                  <CheckCircle className="h-6 w-6 mr-2 text-green-600" />
                  What's Included
                </h2>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                  <div className="flex items-center space-x-3 p-3 bg-green-50 rounded-lg">
                    <Hotel className="h-5 w-5 text-green-600" />
                    <span className="text-sm font-semibold">Accommodation</span>
                  </div>
                  <div className="flex items-center space-x-3 p-3 bg-blue-50 rounded-lg">
                    <ActivityIcon className="h-5 w-5 text-blue-600" />
                    <span className="text-sm font-semibold">Activities</span>
                  </div>
                  <div className="flex items-center space-x-3 p-3 bg-purple-50 rounded-lg">
                    <Utensils className="h-5 w-5 text-purple-600" />
                    <span className="text-sm font-semibold">Meals</span>
                  </div>
                  <div className="flex items-center space-x-3 p-3 bg-orange-50 rounded-lg">
                    <Plane className="h-5 w-5 text-orange-600" />
                    <span className="text-sm font-semibold">Transport</span>
                  </div>
                  <div className="flex items-center space-x-3 p-3 bg-cyan-50 rounded-lg">
                    <Cloud className="h-5 w-5 text-cyan-600" />
                    <span className="text-sm font-semibold">Weather Info</span>
                  </div>
                  <div className="flex items-center space-x-3 p-3 bg-pink-50 rounded-lg">
                    <Info className="h-5 w-5 text-pink-600" />
                    <span className="text-sm font-semibold">Safety Guide</span>
                  </div>
                </div>
              </div>

              {/* Traveler Information Form */}
              <div className="bg-white rounded-2xl shadow-xl p-6">
                <h2 className="text-2xl font-bold mb-6 flex items-center">
                  <Users className="h-6 w-6 mr-2 text-blue-600" />
                  Traveler Information
                </h2>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium mb-2">First Name</label>
                    <input
                      type="text"
                      {...register('firstName', { required: true })}
                      className="w-full px-4 py-2 border rounded-lg"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2">Last Name</label>
                    <input
                      type="text"
                      {...register('lastName', { required: true })}
                      className="w-full px-4 py-2 border rounded-lg"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2">Email</label>
                    <input
                      type="email"
                      {...register('email', { required: true })}
                      className="w-full px-4 py-2 border rounded-lg"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2">Phone</label>
                    <input
                      type="tel"
                      {...register('phone', { required: true })}
                      className="w-full px-4 py-2 border rounded-lg"
                    />
                  </div>
                </div>
              </div>

              {/* Payment Method */}
              <div className="bg-white rounded-2xl shadow-xl p-6">
                <h2 className="text-2xl font-bold mb-6 flex items-center">
                  <DollarSign className="h-6 w-6 mr-2 text-green-600" />
                  Payment Method
                </h2>
                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-4">
                  <div className="flex items-start space-x-2">
                    <Info className="h-5 w-5 text-yellow-600 mt-0.5 flex-shrink-0" />
                    <div className="text-sm text-yellow-800">
                      <strong>Demo Mode:</strong> This is a mock payment for demonstration purposes. No real charges will be made.
                    </div>
                  </div>
                </div>
                <select
                  {...register('paymentMethod', { required: true })}
                  className="w-full px-4 py-2 border rounded-lg"
                >
                  <option value="upi">UPI</option>
                  <option value="credit_card">Credit Card</option>
                  <option value="debit_card">Debit Card</option>
                  <option value="net_banking">Net Banking</option>
                </select>
              </div>
            </div>

            {/* Right Sidebar - Summary */}
            <div className="lg:col-span-1">
              <div className="bg-white rounded-2xl shadow-xl p-6 sticky top-4">
                <h2 className="text-2xl font-bold mb-6">Price Breakdown</h2>
                
                {/* Cost Breakdown */}
                {trip.cost_breakdown && (
                  <div className="space-y-3 mb-6">
                    <div className="flex justify-between items-center pb-2 border-b">
                      <div className="flex items-center space-x-2">
                        <Hotel className="h-4 w-4 text-gray-600" />
                        <span className="text-sm">Accommodation</span>
                      </div>
                      <span className="font-semibold">₹{trip.cost_breakdown.accommodation?.toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between items-center pb-2 border-b">
                      <div className="flex items-center space-x-2">
                        <Plane className="h-4 w-4 text-gray-600" />
                        <span className="text-sm">Transport</span>
                      </div>
                      <span className="font-semibold">₹{trip.cost_breakdown.transport?.toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between items-center pb-2 border-b">
                      <div className="flex items-center space-x-2">
                        <ActivityIcon className="h-4 w-4 text-gray-600" />
                        <span className="text-sm">Activities</span>
                      </div>
                      <span className="font-semibold">₹{trip.cost_breakdown.activities?.toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between items-center pb-2 border-b">
                      <div className="flex items-center space-x-2">
                        <Utensils className="h-4 w-4 text-gray-600" />
                        <span className="text-sm">Meals</span>
                      </div>
                      <span className="font-semibold">₹{trip.cost_breakdown.meals?.toLocaleString()}</span>
                    </div>
                    {trip.cost_breakdown.miscellaneous > 0 && (
                      <div className="flex justify-between items-center pb-2 border-b">
                        <span className="text-sm">Miscellaneous</span>
                        <span className="font-semibold">₹{trip.cost_breakdown.miscellaneous?.toLocaleString()}</span>
                      </div>
                    )}
                  </div>
                )}
                
                {/* Pricing Summary */}
                <div className="space-y-3 pt-4 border-t-2">
                  <div className="flex justify-between text-lg">
                    <span>Subtotal</span>
                    <span className="font-semibold">₹{trip.total_cost?.toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between text-sm text-gray-600">
                    <span>Service Fee</span>
                    <span>₹{(trip.total_cost * 0.02)?.toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between text-sm text-gray-600">
                    <span>GST (3%)</span>
                    <span>₹{(trip.total_cost * 0.03)?.toLocaleString()}</span>
                  </div>
                  <div className="bg-gradient-to-r from-blue-600 to-indigo-600 rounded-lg p-4 mt-4">
                    <div className="flex justify-between items-center text-white">
                      <span className="text-lg font-semibold">Total Amount</span>
                      <span className="text-3xl font-bold">₹{(trip.total_cost * 1.05)?.toLocaleString()}</span>
                    </div>
                  </div>
                </div>
                
                {/* Benefits */}
                <div className="mt-6 bg-green-50 rounded-lg p-4">
                  <div className="text-sm font-semibold text-green-900 mb-2">✨ Booking Benefits</div>
                  <ul className="space-y-1 text-xs text-green-800">
                    <li className="flex items-center space-x-2">
                      <CheckCircle className="h-3 w-3" />
                      <span>Free cancellation up to 24 hours</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <CheckCircle className="h-3 w-3" />
                      <span>24/7 customer support</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <CheckCircle className="h-3 w-3" />
                      <span>Instant booking confirmation</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <CheckCircle className="h-3 w-3" />
                      <span>Downloadable itinerary</span>
                    </li>
                  </ul>
                </div>
                <button
                  type="submit"
                  disabled={loading}
                  className="w-full mt-6 bg-primary text-white py-3 rounded-lg font-semibold hover:bg-primary/90 disabled:opacity-50"
                >
                  {loading ? 'Processing...' : 'Proceed to Payment'}
                </button>
              </div>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default BookingPage;
