import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { User, Mail, Shield, Key, Save } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/card';
import { Avatar, AvatarFallback, AvatarImage } from '../../components/ui/avatar';
import { Separator } from '../../components/ui/separator';
import { useAuthStore } from '../../stores/authStore';
import { settingsAPI } from '../../utils/api';
import toast from 'react-hot-toast';

const AdminProfile = () => {
    const { user, updateUser } = useAuthStore();
    const [loading, setLoading] = useState(false);

    // Initialize state with user data
    const [formData, setFormData] = useState({
        firstName: user?.firstName || '',
        lastName: user?.lastName || '',
        email: user?.email || '',
        currentPassword: '',
        newPassword: ''
    });

    const handleChange = (e) => {
        setFormData({ ...formData, [e.target.id]: e.target.value });
    };

    const handleSave = async () => {
        try {
            setLoading(true);

            // 1. Update Profile Details
            const profileData = {
                firstName: formData.firstName,
                lastName: formData.lastName,
                email: formData.email
            };

            const response = await settingsAPI.updateProfile(profileData);

            // 2. Change Password if provided
            if (formData.currentPassword && formData.newPassword) {
                await settingsAPI.changePassword({
                    currentPassword: formData.currentPassword,
                    newPassword: formData.newPassword
                });
            }

            // Update local store
            updateUser(response.data.user);

            // Clear password fields
            setFormData(prev => ({
                ...prev,
                currentPassword: '',
                newPassword: ''
            }));

            toast.success('Profile updated successfully');
        } catch (error) {
            console.error(error);
            toast.error(error.response?.data?.error || 'Failed to update profile');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="space-y-8">
            <motion.div
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
            >
                <h1 className="text-3xl font-bold text-gray-900 dark:text-white">Admin Profile</h1>
                <p className="text-gray-600 dark:text-slate-400 mt-2">
                    Manage your account settings and preferences.
                </p>
            </motion.div>

            <div className="grid gap-8 md:grid-cols-3">
                {/* Profile Card */}
                <motion.div
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ duration: 0.3, delay: 0.1 }}
                    className="md:col-span-1"
                >
                    <Card className="dark:bg-slate-800 dark:border-slate-700">
                        <CardHeader>
                            <CardTitle>Profile Picture</CardTitle>
                            <CardDescription className="dark:text-slate-400">
                                Update your profile photo.
                            </CardDescription>
                        </CardHeader>
                        <CardContent className="flex flex-col items-center">
                            <Avatar className="h-32 w-32 mb-4">
                                <AvatarImage src={user?.avatar || "/placeholder-avatar.jpg"} />
                                <AvatarFallback className="text-4xl bg-gradient-to-br from-blue-600 to-indigo-600 text-white">
                                    {user?.firstName?.[0]}{user?.lastName?.[0]}
                                </AvatarFallback>
                            </Avatar>
                            <Button variant="outline" className="w-full" disabled>
                                Change Photo
                            </Button>
                        </CardContent>
                    </Card>
                </motion.div>

                {/* Details Form */}
                <motion.div
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ duration: 0.3, delay: 0.2 }}
                    className="md:col-span-2"
                >
                    <Card className="dark:bg-slate-800 dark:border-slate-700">
                        <CardHeader>
                            <CardTitle>Account Details</CardTitle>
                            <CardDescription className="dark:text-slate-400">
                                Update your personal information.
                            </CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-6">
                            <div className="grid gap-4 md:grid-cols-2">
                                <div className="space-y-2">
                                    <Label htmlFor="firstName">First Name</Label>
                                    <div className="relative">
                                        <User className="absolute left-3 top-2.5 h-4 w-4 text-gray-500 dark:text-slate-400" />
                                        <Input
                                            id="firstName"
                                            value={formData.firstName}
                                            onChange={handleChange}
                                            className="pl-9 dark:bg-slate-900"
                                        />
                                    </div>
                                </div>
                                <div className="space-y-2">
                                    <Label htmlFor="lastName">Last Name</Label>
                                    <div className="relative">
                                        <User className="absolute left-3 top-2.5 h-4 w-4 text-gray-500 dark:text-slate-400" />
                                        <Input
                                            id="lastName"
                                            value={formData.lastName}
                                            onChange={handleChange}
                                            className="pl-9 dark:bg-slate-900"
                                        />
                                    </div>
                                </div>
                            </div>

                            <div className="space-y-2">
                                <Label htmlFor="email">Email Address</Label>
                                <div className="relative">
                                    <Mail className="absolute left-3 top-2.5 h-4 w-4 text-gray-500 dark:text-slate-400" />
                                    <Input
                                        id="email"
                                        type="email"
                                        value={formData.email}
                                        onChange={handleChange}
                                        className="pl-9 dark:bg-slate-900"
                                    />
                                </div>
                            </div>

                            <div className="space-y-2">
                                <Label htmlFor="role">Role</Label>
                                <div className="relative">
                                    <Shield className="absolute left-3 top-2.5 h-4 w-4 text-gray-500 dark:text-slate-400" />
                                    <Input
                                        id="role"
                                        value={user?.isAdmin ? "Administrator" : "User"}
                                        disabled
                                        className="pl-9 bg-gray-100 dark:bg-slate-900"
                                    />
                                </div>
                            </div>

                            <Separator className="my-4 dark:bg-slate-700" />

                            <div className="space-y-4">
                                <h3 className="text-lg font-medium text-gray-900 dark:text-white">Change Password</h3>
                                <div className="grid gap-4 md:grid-cols-2">
                                    <div className="space-y-2">
                                        <Label htmlFor="currentPassword">Current Password</Label>
                                        <div className="relative">
                                            <Key className="absolute left-3 top-2.5 h-4 w-4 text-gray-500 dark:text-slate-400" />
                                            <Input
                                                id="currentPassword"
                                                type="password"
                                                value={formData.currentPassword}
                                                onChange={handleChange}
                                                className="pl-9 dark:bg-slate-900"
                                            />
                                        </div>
                                    </div>
                                    <div className="space-y-2">
                                        <Label htmlFor="newPassword">New Password</Label>
                                        <div className="relative">
                                            <Key className="absolute left-3 top-2.5 h-4 w-4 text-gray-500 dark:text-slate-400" />
                                            <Input
                                                id="newPassword"
                                                type="password"
                                                value={formData.newPassword}
                                                onChange={handleChange}
                                                className="pl-9 dark:bg-slate-900"
                                            />
                                        </div>
                                    </div>
                                </div>
                            </div>

                            <div className="flex justify-end pt-4">
                                <Button
                                    className="bg-purple-600 hover:bg-purple-700 text-white"
                                    onClick={handleSave}
                                    disabled={loading}
                                >
                                    <Save className="mr-2 h-4 w-4" />
                                    {loading ? 'Saving...' : 'Save Changes'}
                                </Button>
                            </div>
                        </CardContent>
                    </Card>
                </motion.div>
            </div>
        </div>
    );
};

export default AdminProfile;
