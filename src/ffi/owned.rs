// SPDX-License-Identifier: MPL-2.0
// Copyright ijl (2026)

use core::ptr::NonNull;

use super::{Py_DECREF, Py_INCREF, PyObject};

pub(crate) struct OwnedPyRef {
    ptr: NonNull<PyObject>,
}

impl OwnedPyRef {
    /// # Safety
    ///
    /// `ptr` must be a live, non-null borrowed reference, and the current thread
    /// must be attached to the Python interpreter until this value is dropped.
    #[inline]
    pub(crate) unsafe fn from_borrowed_ptr(ptr: *mut PyObject) -> Self {
        unsafe { Py_INCREF(ptr) };
        Self { ptr: nonnull!(ptr) }
    }
}

impl Drop for OwnedPyRef {
    #[inline]
    fn drop(&mut self) {
        // SAFETY: This owns the reference acquired in from_borrowed_ptr.
        unsafe { Py_DECREF(self.ptr.as_ptr()) };
    }
}
