import { useEffect, useState } from 'react';
import { dataService } from '../services/api';
import { Activity, CheckCircle, AlertTriangle, Clock } from 'lucide-react';

export default function Dashboard() {
  const [stats, setStats] = useState({
    total: 0,
    approved: 0,
    suspicious: 0,
    pending: 0
  });
  
  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await dataService.getRecords();
        const records = response.data;
        setStats({
          total: records.length,
          approved: records.filter((r: any) => r.approval_status === 'APPROVED').length,
          suspicious: records.filter((r: any) => r.suspicious_flag).length,
          pending: records.filter((r: any) => r.approval_status === 'PENDING').length,
        });
      } catch (err) {
        console.error("Failed to fetch dashboard stats", err);
      }
    };
    fetchStats();
  }, []);

  return (
    <div className="space-y-6">
      <h3 className="text-xl font-medium text-slate-800 mb-4">ESG Ingestion Overview</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm flex items-center gap-4">
          <div className="w-12 h-12 bg-blue-50 text-blue-600 rounded-lg flex items-center justify-center">
            <Activity size={24} />
          </div>
          <div>
            <p className="text-sm text-slate-500 font-medium">Total Records</p>
            <p className="text-2xl font-bold text-slate-900">{stats.total}</p>
          </div>
        </div>

        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm flex items-center gap-4">
          <div className="w-12 h-12 bg-green-50 text-green-600 rounded-lg flex items-center justify-center">
            <CheckCircle size={24} />
          </div>
          <div>
            <p className="text-sm text-slate-500 font-medium">Approved</p>
            <p className="text-2xl font-bold text-slate-900">{stats.approved}</p>
          </div>
        </div>

        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm flex items-center gap-4">
          <div className="w-12 h-12 bg-red-50 text-red-600 rounded-lg flex items-center justify-center">
            <AlertTriangle size={24} />
          </div>
          <div>
            <p className="text-sm text-slate-500 font-medium">Suspicious</p>
            <p className="text-2xl font-bold text-slate-900">{stats.suspicious}</p>
          </div>
        </div>

        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm flex items-center gap-4">
          <div className="w-12 h-12 bg-amber-50 text-amber-600 rounded-lg flex items-center justify-center">
            <Clock size={24} />
          </div>
          <div>
            <p className="text-sm text-slate-500 font-medium">Pending Review</p>
            <p className="text-2xl font-bold text-slate-900">{stats.pending}</p>
          </div>
        </div>
      </div>
      
      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm mt-8">
        <h4 className="text-lg font-medium text-slate-800 mb-4">Recent Activity</h4>
        <div className="text-sm text-slate-500 text-center py-12">
          Dashboard visualizations will appear here. Navigate to "Upload Data" to begin.
        </div>
      </div>
    </div>
  );
}
