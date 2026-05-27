import { useEffect, useState } from 'react';
import { dataService } from '../services/api';
import { format } from 'date-fns';
import { History, ArrowRight } from 'lucide-react';

export default function AuditTimeline() {
  const [logs, setLogs] = useState<any[]>([]);

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const res = await dataService.getAuditLogs();
        setLogs(res.data);
      } catch (err) {
        console.error("Failed to fetch logs", err);
      }
    };
    fetchLogs();
  }, []);

  return (
    <div className="bg-white p-8 rounded-xl border border-slate-200 shadow-sm max-w-4xl mx-auto">
      <h3 className="text-xl font-medium text-slate-800 mb-8 flex items-center gap-2">
        <History className="text-brand-600" /> Audit Timeline
      </h3>
      
      <div className="space-y-8">
        {logs.map((log, i) => (
          <div key={log.id} className="relative pl-8 sm:pl-32 py-2 group">
            {/* Timeline Line */}
            <div className="absolute left-4 sm:left-28 top-0 bottom-0 w-px bg-slate-200 group-last:bottom-auto group-last:h-full"></div>
            
            {/* Timeline Dot */}
            <div className="absolute left-[11px] sm:left-[107px] top-4 w-3 h-3 rounded-full bg-brand-500 border-4 border-white shadow-sm"></div>
            
            {/* Timestamp */}
            <div className="hidden sm:block absolute left-0 top-3 w-20 text-right">
              <div className="text-xs font-medium text-slate-500">{format(new Date(log.timestamp), 'MMM d')}</div>
              <div className="text-xs text-slate-400">{format(new Date(log.timestamp), 'HH:mm')}</div>
            </div>

            {/* Content */}
            <div className="bg-slate-50 rounded-lg p-4 border border-slate-100">
              <div className="flex flex-wrap items-center justify-between gap-4 mb-2">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-slate-800">{log.action}</span>
                  <span className="text-slate-500 text-sm">on record ID {log.record}</span>
                </div>
                <div className="text-sm font-medium bg-slate-200 text-slate-700 px-2 py-0.5 rounded">
                  User ID: {log.user}
                </div>
              </div>
              
              {log.changes && (
                <div className="mt-4 bg-white p-3 rounded border border-slate-200 text-sm overflow-x-auto">
                  <div className="flex items-center gap-4 text-slate-600">
                    <div>
                      <span className="font-medium text-slate-400 block mb-1">Before</span>
                      <pre className="text-xs">{JSON.stringify(JSON.parse(log.changes).before, null, 2)}</pre>
                    </div>
                    <ArrowRight className="text-slate-300" />
                    <div>
                      <span className="font-medium text-brand-500 block mb-1">After</span>
                      <pre className="text-xs">{JSON.stringify(JSON.parse(log.changes).after, null, 2)}</pre>
                    </div>
                  </div>
                  {JSON.parse(log.changes).notes && (
                    <div className="mt-3 pt-3 border-t border-slate-100 italic text-slate-500 text-xs">
                      Note: {JSON.parse(log.changes).notes}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}

        {logs.length === 0 && (
          <div className="text-center py-12 text-slate-500">
            No audit logs found. Perform some review actions first.
          </div>
        )}
      </div>
    </div>
  );
}
