import React, { useState } from 'react';
import { NavLink } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard,
  Users,
  Wrench,
  Settings,
  BarChart3,
  X,
  ChevronLeft,
  ChevronRight,
  User,
  LogOut,
  Shield,
} from 'lucide-react';
import { Button } from '../ui/button';
import { ScrollArea } from '../ui/scroll-area';
import { Separator } from '../ui/separator';
import { Avatar, AvatarFallback, AvatarImage } from '../ui/avatar';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '../ui/dropdown-menu';
import { cn } from '../../lib/utils';
import toast from 'react-hot-toast';
import { useAuthStore } from '../../stores/authStore';

const adminNavigationItems = [
  {
    title: 'Overview',
    items: [
      {
        title: 'Dashboard',
        href: '/admin',
        icon: LayoutDashboard,
      },
      {
        title: 'Analytics',
        href: '/admin/analytics',
        icon: BarChart3,
      },
    ],
  },
  {
    title: 'Management',
    items: [
      {
        title: 'Users',
        href: '/admin/users',
        icon: Users,
      },
      {
        title: 'Tools',
        href: '/admin/tools',
        icon: Wrench,
      },
    ],
  },
  {
    title: 'Configuration',
    items: [
      {
        title: 'Settings',
        href: '/admin/settings',
        icon: Settings,
      },
    ],
  },
];

const AdminSidebar = ({ isOpen, onClose, isMobile = false }) => {
  const [isCollapsed, setIsCollapsed] = useState(false);
  const { user, logout } = useAuthStore();

  const handleToggleCollapse = () => {
    setIsCollapsed(!isCollapsed);
  };

  const handleLogout = () => {
    logout();
    toast.success('Logged out successfully');
  };

  const sidebarVariants = {
    expanded: {
      width: 256,
      transition: {
        duration: 0.3,
        ease: "easeInOut"
      }
    },
    collapsed: {
      width: 80,
      transition: {
        duration: 0.3,
        ease: "easeInOut"
      }
    }
  };

  const contentVariants = {
    expanded: {
      opacity: 1,
      transition: {
        delay: 0.1,
        duration: 0.2
      }
    },
    collapsed: {
      opacity: 0,
      transition: {
        duration: 0.1
      }
    }
  };

  return (
    <>
      {/* Sidebar Container */}
      <aside
        className={cn(
          'fixed left-0 top-0 z-50 h-full transition-transform duration-300 ease-in-out md:relative md:translate-x-0 group shrink-0',
          // Mobile visibility logic managed by parent layout passing props or simple class toggle
          isMobile
            ? (isOpen ? 'translate-x-0' : '-translate-x-full')
            : 'translate-x-0'
        )}
      >

        {/* Animated Background & Content */}
        <motion.div
          variants={sidebarVariants}
          animate={isCollapsed ? "collapsed" : "expanded"}
          className={cn(
            'h-full border-r overflow-hidden',
            'bg-white/95 dark:bg-slate-900/95 backdrop-blur-xl shadow-xl dark:border-slate-800'
          )}
        >
          <div className="flex h-full flex-col w-full relative">

            {/* Header */}
            <div className="flex h-16 items-center justify-between px-4 border-b dark:border-slate-800">
              {/* Admin Badge */}
              <div className={`hidden md:flex items-center gap-2 ${isCollapsed ? 'justify-center w-full' : ''}`}>
                <Shield className="h-5 w-5 text-blue-600 dark:text-blue-400 flex-shrink-0" />
                {!isCollapsed && (
                  <span className="text-xs font-semibold text-blue-600 dark:text-blue-400 whitespace-nowrap">ADMIN</span>
                )}
              </div>

              {/* Mobile close button */}
              <div className="md:hidden ml-auto">
                <Button variant="ghost" size="icon" onClick={onClose}>
                  <X className="h-5 w-5" />
                </Button>
              </div>
            </div>

            {/* Navigation */}
            <ScrollArea className="flex-1 px-3 py-4 [&_[data-slot=scroll-area-scrollbar]]:hidden [scrollbar-width:none] [-ms-overflow-style:none]">
              <nav className="space-y-6">
                {adminNavigationItems.map((section, sectionIndex) => (
                  <div key={section.title}>
                    <AnimatePresence>
                      {!isCollapsed && (
                        <motion.h3
                          variants={contentVariants}
                          initial="collapsed"
                          animate="expanded"
                          exit="collapsed"
                          className="mb-2 px-3 text-xs font-semibold text-gray-500 dark:text-slate-400 uppercase tracking-wider"
                        >
                          {section.title}
                        </motion.h3>
                      )}
                    </AnimatePresence>

                    <div className="space-y-1">
                      {section.items.map((item) => (
                        <NavLink
                          key={item.href}
                          to={item.href === '/admin' ? '/admin/dashboard' : item.href}
                          onClick={() => {
                            if (isMobile) {
                              onClose();
                            }
                          }}
                          className={({ isActive }) =>
                            cn(
                              'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-all hover:bg-blue-50 dark:hover:bg-slate-800 hover:text-blue-700 dark:hover:text-blue-400 group relative',
                              isActive
                                ? 'bg-blue-100 dark:bg-blue-950 text-blue-700 dark:text-blue-400 shadow-sm border-l-4 border-blue-600 dark:border-blue-400'
                                : 'text-gray-600 dark:text-slate-400 hover:text-blue-700 dark:hover:text-blue-400',
                              isCollapsed && 'justify-center px-2'
                            )
                          }
                        >
                          <item.icon className={cn("h-5 w-5 flex-shrink-0", isCollapsed && "h-6 w-6")} />

                          <AnimatePresence>
                            {!isCollapsed && (
                              <motion.span
                                variants={contentVariants}
                                initial="collapsed"
                                animate="expanded"
                                exit="collapsed"
                                className="truncate"
                              >
                                {item.title}
                              </motion.span>
                            )}
                          </AnimatePresence>

                          {/* Tooltip for collapsed state */}
                          {isCollapsed && (
                            <div className="absolute left-full ml-2 px-2 py-1 bg-gray-900 dark:bg-slate-700 text-white text-xs rounded opacity-0 group-hover:opacity-100 transition-opacity duration-200 pointer-events-none whitespace-nowrap z-50">
                              {item.title}
                            </div>
                          )}
                        </NavLink>
                      ))}
                    </div>

                    {sectionIndex < adminNavigationItems.length - 1 && (
                      <Separator className="mt-4 dark:bg-slate-800" />
                    )}
                  </div>
                ))}
              </nav>
            </ScrollArea>

            {/* User Profile Section */}
            <div className="border-t dark:border-slate-800 p-4">
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button
                    variant="ghost"
                    className={cn(
                      "w-full justify-start p-3 h-auto hover:bg-gray-50 dark:hover:bg-slate-800",
                      isCollapsed && "justify-center px-2"
                    )}
                  >
                    <div className="flex items-center space-x-3">
                      <Avatar className="h-8 w-8">
                        <AvatarImage src={user?.avatar || "/placeholder-avatar.jpg"} />
                        <AvatarFallback className="bg-gradient-to-br from-blue-600 to-indigo-600 text-white font-semibold">
                          {user?.firstName?.[0]}{user?.lastName?.[0]}
                        </AvatarFallback>
                      </Avatar>

                      <AnimatePresence>
                        {!isCollapsed && (
                          <motion.div
                            variants={contentVariants}
                            initial="collapsed"
                            animate="expanded"
                            exit="collapsed"
                            className="flex-1 min-w-0 text-left"
                          >
                            <div className="flex items-center gap-1">
                              <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
                                {user?.firstName} {user?.lastName}
                              </p>
                              <Shield className="h-3 w-3 text-blue-600 dark:text-blue-400" />
                            </div>
                            <p className="text-xs text-gray-500 dark:text-slate-400 truncate">{user?.email}</p>
                          </motion.div>
                        )}
                      </AnimatePresence>
                    </div>
                  </Button>
                </DropdownMenuTrigger>

                <DropdownMenuContent align="end" className="w-56 dark:bg-slate-800 dark:border-slate-700">
                  <DropdownMenuItem asChild>
                    <NavLink to="/admin/profile" className="flex items-center dark:text-slate-200">
                      <User className="mr-2 h-4 w-4" />
                      Admin Profile
                    </NavLink>
                  </DropdownMenuItem>
                  <DropdownMenuItem asChild>
                    <NavLink to="/admin/settings" className="flex items-center dark:text-slate-200">
                      <Settings className="mr-2 h-4 w-4" />
                      Settings
                    </NavLink>
                  </DropdownMenuItem>
                  <DropdownMenuSeparator className="dark:bg-slate-700" />
                  <DropdownMenuItem onClick={handleLogout} className="text-red-600 dark:text-red-400">
                    <LogOut className="mr-2 h-4 w-4" />
                    Logout
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </div>
          </div>
        </motion.div>

        {/* Floating Desktop Toggle Button - Moved to bottom for correct z-index stacking */}
        <div className="hidden md:block absolute -right-3 top-6 z-50">
          <Button
            variant="outline"
            size="icon"
            onClick={handleToggleCollapse}
            className="h-6 w-6 rounded-full border shadow-md p-0 bg-white dark:bg-slate-800 border-gray-200 dark:border-slate-700 hover:bg-gray-100 dark:hover:bg-slate-700 text-gray-400 dark:text-slate-400"
          >
            {isCollapsed ? (
              <ChevronRight className="h-3 w-3" />
            ) : (
              <ChevronLeft className="h-3 w-3" />
            )}
          </Button>
        </div>
      </aside>
    </>
  );
};

export default AdminSidebar;
