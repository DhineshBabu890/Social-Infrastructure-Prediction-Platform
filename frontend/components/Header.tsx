export default function Header() {
  return (
    <header className="border-b border-slate-700 bg-gradient-to-r from-slate-900/80 to-slate-800/80 backdrop-blur-md sticky top-0 z-50">
      <div className="container mx-auto px-4 py-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 via-cyan-400 to-blue-500 bg-clip-text text-transparent">
              CivicAI
            </h1>
            <p className="text-slate-400 text-xs mt-1">
              Infrastructure Intelligence Platform
            </p>
          </div>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-green-500/10 border border-green-500/30">
                <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></div>
                <span className="text-green-400 text-xs font-medium">Active</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}
