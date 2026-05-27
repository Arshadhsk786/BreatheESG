import { useState, useEffect } from 'react';
import { dataService } from '../services/api';
import { UploadCloud, CheckCircle } from 'lucide-react';

export default function Upload() {
  const [dataSources, setDataSources] = useState<any[]>([]);
  const [selectedSource, setSelectedSource] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');

  useEffect(() => {
    dataService.getDataSources().then(res => {
      setDataSources(res.data);
      if (res.data.length > 0) setSelectedSource(res.data[0].id);
    });
  }, []);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || !selectedSource) return;

    setLoading(true);
    setMessage('');
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('data_source', selectedSource);

    try {
      await dataService.uploadData(formData);
      setMessage('File uploaded successfully and sent for processing.');
      setFile(null);
    } catch (err) {
      setMessage('Failed to upload file.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto bg-white p-8 rounded-xl border border-slate-200 shadow-sm">
      <h3 className="text-xl font-medium text-slate-800 mb-6">Upload ESG Data</h3>
      
      {message && (
        <div className={`p-4 mb-6 rounded-md flex items-center gap-2 ${message.includes('successfully') ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
          <CheckCircle size={20} /> {message}
        </div>
      )}

      <form onSubmit={handleUpload} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-2">Data Source</label>
          <select 
            value={selectedSource}
            onChange={(e) => setSelectedSource(e.target.value)}
            className="w-full border border-slate-300 rounded-lg p-3 text-slate-700 focus:ring-brand-500 focus:border-brand-500"
          >
            {dataSources.map(ds => (
              <option key={ds.id} value={ds.id}>{ds.name} ({ds.source_type})</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-2">File</label>
          <div className="border-2 border-dashed border-slate-300 rounded-lg p-12 text-center hover:bg-slate-50 transition-colors">
            <input 
              type="file" 
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="hidden" 
              id="file-upload"
            />
            <label htmlFor="file-upload" className="cursor-pointer flex flex-col items-center">
              <UploadCloud size={48} className="text-slate-400 mb-4" />
              <span className="text-brand-600 font-medium">Click to select a file</span>
              <span className="text-slate-500 text-sm mt-1">{file ? file.name : 'CSV or JSON depending on source'}</span>
            </label>
          </div>
        </div>

        <button 
          type="submit" 
          disabled={loading || !file}
          className="w-full bg-brand-600 text-white font-medium py-3 rounded-lg hover:bg-brand-700 transition-colors disabled:opacity-50"
        >
          {loading ? 'Uploading...' : 'Upload Data'}
        </button>
      </form>
    </div>
  );
}
