import React, { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  Users,
  FolderOpen,
  FileText,
  Receipt,
  Calendar,
  Settings,
  CreditCard,
  BarChart3,
  X,
  ChevronLeft,
  ChevronRight,
  User,
  LogOut,
  Crown
} from 'lucide-react';
import { Button } from '../ui/button';
import { Separator } from '../ui/separator';
import { Avatar, AvatarFallback, AvatarImage } from '../ui/avatar';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '../ui/dropdown-menu';
import { cn } from '../../lib/utils';
import { useThemeStore } from '../../stores/themeStore';
import { useAuthStore } from '../../stores/authStore';
import toast from 'react-hot-toast';

const navigationItems = [
  {
    title: 'Overview',
    items: [
      { title: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
      { title: 'Analytics', href: '/analytics', icon: BarChart3 },
    ],
  },
  {
    title: 'Management',
    items: [
      { title: 'Clients', href: '/clients', icon: Users },
      { title: 'Projects', href: '/projects', icon: FolderOpen },
      { title: 'Documents', href: '/documents', icon: FileText },
      { title: 'Invoices', href: '/invoices', icon: Receipt },
    ],
  },
  {
    title: 'Tools',
    items: [
      { title: 'Calendar', href: '/calendar', icon: Calendar },
      { title: 'Payments', href: '/payments', icon: CreditCard },
    ],
  },
  {
    title: 'Settings',
    items: [
      { title: 'Settings', href: '/settings', icon: Settings },
    ],
  },
];

const Sidebar = ({ isOpen, onClose, isMobile = false }) => {
  const [isCollapsed, setIsCollapsed] = useState(false);
  const { theme } = useThemeStore();
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();
  const isDark = theme === 'dark';

  // On mobile, always use full width; on desktop, respect collapsed state
  const sidebarWidth = isMobile ? 280 : (isCollapsed ? 80 : 256);

  const handleLogout = () => {
    logout();
    toast.success('Logged out successfully');
    navigate('/login');
  };

  return (
    <aside
      className={cn(
        // Base styles - use fixed height for full viewport
        "flex-shrink-0 transition-all duration-300 ease-in-out",
        // Mobile: fixed position, full viewport height
        isMobile && "fixed left-0 top-0 z-50 h-screen",
        isMobile && (isOpen ? "translate-x-0" : "-translate-x-full"),
        // Desktop: relative position in flex, full height
        !isMobile && "relative h-screen",
        !isMobile && (isOpen ? "translate-x-0" : "-translate-x-full md:-ml-[256px]")
      )}
      style={{ width: sidebarWidth }}
    >
      {/* Inner container - full height with flex column */}
      <div
        className={cn(
          "h-full w-full border-r flex flex-col overflow-hidden",
          isDark
            ? 'bg-slate-900 border-slate-700 text-slate-100'
            : 'bg-white border-gray-200 text-gray-900',
          'shadow-xl'
        )}
      >
        {/* Header - Fixed height, never shrinks */}
        <div className={cn(
          "h-16 min-h-[64px] flex items-center justify-between px-4 border-b flex-shrink-0",
          isDark ? 'border-slate-700' : 'border-gray-200'
        )}>
          {/* Logo */}
          {!isCollapsed ? (
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-gradient-to-br from-purple-600 to-indigo-600 rounded-lg flex items-center justify-center shadow-lg flex-shrink-0">
                <span className="text-white font-bold text-sm">FT</span>
              </div>
              <span className="font-bold text-lg bg-gradient-to-r from-purple-600 to-indigo-600 bg-clip-text text-transparent whitespace-nowrap">
                Freelancer
              </span>
            </div>
          ) : (
            <div className="w-full flex justify-center">
              <div className="w-8 h-8 bg-gradient-to-br from-purple-600 to-indigo-600 rounded-lg flex items-center justify-center shadow-lg">
                <span className="text-white font-bold text-sm">FT</span>
              </div>
            </div>
          )}

          {/* Header Controls */}
          <div className="flex items-center gap-1">
            {/* Collapse Toggle - Desktop only */}
            {!isMobile && (
              <Button
                variant="ghost"
                size="icon"
                onClick={() => setIsCollapsed(!isCollapsed)}
                className={cn(
                  "h-8 w-8",
                  isDark ? 'hover:bg-slate-700' : 'hover:bg-gray-100'
                )}
                title={isCollapsed ? "Expand sidebar" : "Collapse sidebar"}
              >
                {isCollapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
              </Button>
            )}

            {/* Close Button - Mobile only */}
            {isMobile && (
              <Button
                variant="ghost"
                size="icon"
                onClick={onClose}
                className={cn(
                  "h-8 w-8",
                  isDark ? 'hover:bg-slate-700' : 'hover:bg-gray-100'
                )}
              >
                <X className="h-5 w-5" />
              </Button>
            )}
          </div>
        </div>

        {/* Navigation - Scrollable area that takes remaining space */}
        <div className="flex-1 overflow-y-auto overflow-x-hidden px-3 py-4 scrollbar-hide">
          <nav className="space-y-6">
            {navigationItems.map((section, sectionIndex) => (
              <div key={section.title}>
                {/* Section Title */}
                {!isCollapsed && (
                  <h3 className={cn(
                    "mb-2 px-3 text-xs font-semibold uppercase tracking-wider",
                    isDark ? 'text-slate-400' : 'text-gray-500'
                  )}>
                    {section.title}
                  </h3>
                )}

                {/* Nav Items */}
                <div className="space-y-1">
                  {section.items.map((item) => (
                    <NavLink
                      key={item.href}
                      to={item.href}
                      onClick={() => isMobile && onClose()}
                      className={({ isActive }) =>
                        cn(
                          'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-all group relative',
                          isActive
                            ? isDark
                              ? 'bg-purple-600/20 text-purple-400 border-l-4 border-purple-500'
                              : 'bg-purple-50 text-purple-700 border-l-4 border-purple-600'
                            : isDark
                              ? 'text-slate-300 hover:bg-slate-800 hover:text-white'
                              : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900',
                          isCollapsed && 'justify-center px-2'
                        )
                      }
                    >
                      <item.icon className={cn("h-5 w-5 flex-shrink-0", isCollapsed && "h-6 w-6")} />

                      {!isCollapsed && (
                        <span className="truncate">{item.title}</span>
                      )}

                      {/* Tooltip for collapsed state */}
                      {isCollapsed && (
                        <div className={cn(
                          "absolute left-full ml-3 px-2 py-1 text-xs font-medium rounded shadow-lg",
                          "opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50",
                          isDark ? 'bg-slate-700 text-white' : 'bg-gray-900 text-white'
                        )}>
                          {item.title}
                        </div>
                      )}
                    </NavLink>
                  ))}
                </div>

                {sectionIndex < navigationItems.length - 1 && (
                  <Separator className={cn("mt-4", isDark ? 'bg-slate-700' : 'bg-gray-200')} />
                )}
              </div>
            ))}
          </nav>
        </div>

        {/* User Profile - Fixed at bottom, never shrinks */}
        <div className={cn(
          "border-t p-4 flex-shrink-0",
          isDark ? 'border-slate-700' : 'border-gray-200'
        )}>
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button
                variant="ghost"
                className={cn(
                  "w-full h-auto p-2",
                  isDark ? 'hover:bg-slate-800' : 'hover:bg-gray-100',
                  isCollapsed ? "justify-center" : "justify-start"
                )}
              >
                <div className={cn("flex items-center", isCollapsed ? "" : "gap-3")}>
                  <Avatar className="h-8 w-8 flex-shrink-0">
                    <AvatarImage src={user?.avatar || "/placeholder-avatar.jpg"} />
                    <AvatarFallback className="bg-gradient-to-br from-blue-600 to-indigo-600 text-white font-semibold text-xs">
                      {user?.firstName?.[0]}{user?.lastName?.[0]}
                    </AvatarFallback>
                  </Avatar>

                  {!isCollapsed && (
                    <div className="flex-1 text-left min-w-0">
                      <div className="flex items-center gap-1">
                        <p className={cn("text-sm font-medium truncate", isDark ? 'text-slate-100' : 'text-gray-900')}>
                          {user?.firstName} {user?.lastName}
                        </p>
                        <Crown className="h-3 w-3 text-yellow-500 flex-shrink-0" />
                      </div>
                      <p className={cn("text-xs truncate", isDark ? 'text-slate-400' : 'text-gray-500')}>
                        {user?.email}
                      </p>
                    </div>
                  )}
                </div>
              </Button>
            </DropdownMenuTrigger>

            <DropdownMenuContent
              align={isCollapsed ? "center" : "end"}
              side="top"
              className={cn("w-56", isDark ? 'bg-slate-800 border-slate-700' : '')}
            >
              <DropdownMenuItem asChild>
                <NavLink to="/profile" className="flex items-center cursor-pointer">
                  <User className="mr-2 h-4 w-4" />
                  Profile
                </NavLink>
              </DropdownMenuItem>
              <DropdownMenuItem asChild>
                <NavLink to="/settings" className="flex items-center cursor-pointer">
                  <Settings className="mr-2 h-4 w-4" />
                  Settings
                </NavLink>
              </DropdownMenuItem>
              <DropdownMenuSeparator className={isDark ? 'bg-slate-700' : ''} />
              <DropdownMenuItem
                onClick={handleLogout}
                className={cn("text-red-600 cursor-pointer", isDark && 'hover:bg-slate-700')}
              >
                <LogOut className="mr-2 h-4 w-4" />
                Logout
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
