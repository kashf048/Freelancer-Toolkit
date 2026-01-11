import React from 'react';
import { Menu, Moon, Sun, Bell } from 'lucide-react';
import { Button } from '../ui/button';
import { cn } from '../../lib/utils';
import { useThemeStore } from '../../stores/themeStore';

const AdminHeader = ({ onMenuClick, sidebarOpen, isMobile }) => {
  const { theme, toggleTheme } = useThemeStore();
  const isDark = theme === 'dark';

  return (
    <header className={cn(
      "sticky top-0 z-30 border-b backdrop-blur-xl",
      isDark
        ? 'bg-slate-900/95 border-slate-800'
        : 'bg-white/95 border-gray-200'
    )}>
      <div className="flex h-16 items-center justify-between px-4 sm:px-6">
        {/* Left side - Menu button & Title */}
        <div className="flex items-center gap-4">
          {/* Toggle Button - Always visible */}
          <Button
            variant="ghost"
            size="icon"
            onClick={onMenuClick}
            className={cn(
              "transition-colors",
              isDark ? 'hover:bg-slate-800' : 'hover:bg-gray-100'
            )}
            title="Toggle sidebar"
          >
            <Menu className="h-5 w-5" />
          </Button>

          <h1 className={cn(
            "text-lg font-semibold",
            isDark ? 'text-white' : 'text-gray-900'
          )}>
            Admin Dashboard
          </h1>
        </div>

        {/* Right side - Actions */}
        <div className="flex items-center gap-2">
          {/* Notifications */}
          <Button
            variant="ghost"
            size="icon"
            className={cn(
              "relative",
              isDark ? 'hover:bg-slate-800' : 'hover:bg-gray-100'
            )}
          >
            <Bell className="h-5 w-5" />
            <span className="absolute top-1 right-1 h-2 w-2 bg-red-500 rounded-full"></span>
          </Button>

          {/* Theme toggle */}
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleTheme}
            className={cn(
              isDark ? 'hover:bg-slate-800' : 'hover:bg-gray-100'
            )}
            title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
          >
            {theme === 'dark' ? (
              <Sun className="h-5 w-5 text-yellow-400" />
            ) : (
              <Moon className="h-5 w-5" />
            )}
          </Button>
        </div>
      </div>
    </header>
  );
};

export default AdminHeader;
