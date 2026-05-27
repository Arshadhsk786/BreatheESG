import { useEffect, useState } from 'react';
import { dataService } from '../services/api';
import { AlertTriangle, Check, X } from 'lucide-react';
import { format } from 'date-fns';

export default function ReviewQueue() {
  const [records, setRecords] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('PENDING');

  const fetchRecords = async () => {
    try {
      const res = await dataService.getRecords({ approval_status: filter });
      setRecords(res.data);
    } catch (err) {
      console.error("Failed to fetch records", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRecords();
  }, [filter]);

  const handleReview = async (id: string, action: 'APPROVE' | 'REJECT') => {
    try {
      await dataService.submitReview(id, action);
      fetchRecords(); // Refresh
    } catch (err) {
      alert("Failed to submit review");
    }
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
      <div className="p-6 border-b border-slate-200 flex justify-between items-center bg-slate-50">
        <h3 className="text-lg font-medium text-slate-800">Review Queue</h3>
        <select 
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="border border-slate-300 rounded-md px-3 py-1.5 text-sm"
        >
          <option value="PENDING">Pending Review</option>
          <option value="APPROVED">Approved</option>
          <option value="REJECTED">Rejected</option>
        </select>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-slate-500 uppercase text-xs font-semibold">
            <tr>
              <th className="px-6 py-4">Source Ref</th>
              <th className="px-6 py-4">Scope</th>
              <th className="px-6 py-4">Original Data</th>
              <th className="px-6 py-4">CO2e (kg)</th>
              <th className="px-6 py-4">Flags</th>
              <th className="px-6 py-4 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {records.map(record => (
              <tr key={record.id} className="hover:bg-slate-50 transition-colors">
                <td className="px-6 py-4 font-medium text-slate-900">{record.source_reference}</td>
                <td className="px-6 py-4">
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-100 text-slate-800">
                    {record.scope_category}
                  </span>
                </td>
                <td className="px-6 py-4 text-slate-600">
                  {Number(record.original_value).toFixed(2)} {record.original_unit}
                </td>
                <td className="px-6 py-4 font-semibold text-brand-600">
                  {Number(record.co2e_value).toFixed(2)}
                </td>
                <td className="px-6 py-4">
                  {record.suspicious_flag ? (
                    <div className="flex items-center gap-1 text-red-600 text-xs font-medium" title={record.suspicious_reason}>
                      <AlertTriangle size={14} /> Suspicious
                    </div>
                  ) : (
                    <span className="text-slate-400 text-xs">None</span>
                  )}
                </td>
                <td className="px-6 py-4 text-right">
                  {record.approval_status === 'PENDING' && (
                    <div className="flex justify-end gap-2">
                      <button 
                        onClick={() => handleReview(record.id, 'APPROVE')}
                        className="p-1.5 text-green-600 hover:bg-green-50 rounded transition-colors"
                        title="Approve"
                      >
                        <Check size={18} />
                      </button>
                      <button 
                        onClick={() => handleReview(record.id, 'REJECT')}
                        className="p-1.5 text-red-600 hover:bg-red-50 rounded transition-colors"
                        title="Reject"
                      >
                        <X size={18} />
                      </button>
                    </div>
                  )}
                  {record.approval_status !== 'PENDING' && (
                    <span className="text-slate-500 font-medium">{record.approval_status}</span>
                  )}
                </td>
              </tr>
            ))}
            {records.length === 0 && (
              <tr>
                <td colSpan={6} className="px-6 py-12 text-center text-slate-500">
                  No records found for this filter.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
