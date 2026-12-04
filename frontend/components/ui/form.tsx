"use client";

import * as React from "react";
import {
  Controller,
  FormProvider,
  useFormContext,
  type ControllerProps,
  type FieldPath,
  type FieldValues,
  type UseFormReturn,
} from "react-hook-form";

const FormFieldContext = React.createContext<{ name: string } | null>(null);
const FormItemContext = React.createContext<{ id: string } | null>(null);

function Form<TFieldValues extends FieldValues>({
  children,
  ...methods
}: UseFormReturn<TFieldValues> & { children: React.ReactNode }) {
  return <FormProvider {...methods}>{children}</FormProvider>;
}

function FormField<
  TFieldValues extends FieldValues,
  TName extends FieldPath<TFieldValues>,
>(props: ControllerProps<TFieldValues, TName>) {
  return (
    <FormFieldContext.Provider value={{ name: props.name }}>
      <Controller {...props} />
    </FormFieldContext.Provider>
  );
}

function useFormField() {
  const fieldContext = React.useContext(FormFieldContext);
  const itemContext = React.useContext(FormItemContext);
  const { getFieldState, formState } = useFormContext();

  if (!fieldContext || !itemContext) {
    throw new Error("Form components must be used inside FormField and FormItem.");
  }

  const fieldState = getFieldState(
    fieldContext.name as FieldPath<FieldValues>,
    formState,
  );

  return {
    id: itemContext.id,
    formItemId: `${itemContext.id}-form-item`,
    formMessageId: `${itemContext.id}-form-message`,
    error: fieldState.error,
  };
}

function FormItem({
  className,
  ...props
}: React.ComponentProps<"div">) {
  const id = React.useId();

  return (
    <FormItemContext.Provider value={{ id }}>
      <div className={className} {...props} />
    </FormItemContext.Provider>
  );
}

function FormLabel({
  className,
  ...props
}: React.ComponentProps<"label">) {
  const { id } = useFormField();

  return <label htmlFor={id} className={className} {...props} />;
}

function FormControl({
  children,
}: {
  children: React.ReactElement<{
    id?: string;
    "aria-describedby"?: string;
    "aria-invalid"?: boolean;
  }>;
}) {
  const { id, formMessageId, error } = useFormField();

  return React.cloneElement(children, {
    id,
    "aria-describedby": error ? formMessageId : undefined,
    "aria-invalid": Boolean(error),
  });
}

function FormMessage({
  className,
  children,
  ...props
}: React.ComponentProps<"p">) {
  const { error, formMessageId } = useFormField();
  const message = error?.message?.toString() || children;

  if (!message) {
    return null;
  }

  return (
    <p
      id={formMessageId}
      className={className}
      {...props}
    >
      {message}
    </p>
  );
}

export { Form, FormControl, FormField, FormItem, FormLabel, FormMessage };
